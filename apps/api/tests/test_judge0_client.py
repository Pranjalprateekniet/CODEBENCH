"""Unit tests for Judge0 language registry and async httpx client."""

import base64
import json

import httpx
import pytest

from app.execution.judge0_client import Judge0Client, Judge0UnavailableError
from app.execution.languages import get_language_spec


def _b64(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def test_language_registry_defaults_and_override(monkeypatch: pytest.MonkeyPatch) -> None:
    assert get_language_spec("java").judge0_id == 62
    assert get_language_spec("python").judge0_id == 71
    assert get_language_spec("cpp").judge0_id == 54

    monkeypatch.setenv("JUDGE0_LANG_JAVA", "91")
    assert get_language_spec("java").judge0_id == 91

    with pytest.raises(ValueError, match="Unsupported"):
        get_language_spec("rust")


@pytest.mark.anyio
async def test_client_submit_poll_auth_and_base64() -> None:
    seen_headers: list[dict[str, str]] = []
    invalid_utf8_b64 = base64.b64encode(b"ok\xff\xfe").decode("ascii")

    def handler(request: httpx.Request) -> httpx.Response:
        seen_headers.append(dict(request.headers))
        if request.method == "GET" and request.url.path == "/about":
            return httpx.Response(200, json={"version": "1.13.1"})
        if request.method == "POST" and request.url.path == "/submissions":
            assert request.url.params["base64_encoded"] == "true"
            body = json.loads(request.content.decode("utf-8"))
            assert base64.b64decode(body["source_code"]).decode("utf-8") == "print('hi')"
            return httpx.Response(201, json={"token": "tok-123"})
        if request.method == "GET" and request.url.path == "/submissions/tok-123":
            assert request.url.params["base64_encoded"] == "true"
            return httpx.Response(
                200,
                json={
                    "token": "tok-123",
                    "status": {"id": 3, "description": "Accepted"},
                    "stdout": _b64("hi\n"),
                    "stderr": invalid_utf8_b64,
                    "compile_output": None,
                    "message": None,
                    "time": "0.01",
                    "memory": 4096,
                },
            )
        return httpx.Response(404)

    client = Judge0Client(
        base_url="http://judge0.local:2358",
        auth_token="secret-tok",
        transport=httpx.MockTransport(handler),
    )
    assert await client.health_check() is True
    token = await client.create_submission(language_id=71, source_code="print('hi')")
    assert token == "tok-123"

    result = await client.get_submission(token)
    assert result.status_id == 3
    assert result.status_description == "Accepted"
    assert result.stdout == "hi\n"
    assert result.stderr == "ok\ufffd\ufffd"
    assert result.compile_output is None
    assert result.message is None
    assert all(h.get("x-auth-token") == "secret-tok" for h in seen_headers)


@pytest.mark.anyio
async def test_client_raises_on_5xx_and_timeout() -> None:
    def handler_503(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(503, text="unavailable")

    client_503 = Judge0Client(
        base_url="http://judge0.local:2358",
        transport=httpx.MockTransport(handler_503),
    )
    with pytest.raises(Judge0UnavailableError, match="503"):
        await client_503.health_check()

    def handler_timeout(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("timed out", request=request)

    client_timeout = Judge0Client(
        base_url="http://judge0.local:2358",
        transport=httpx.MockTransport(handler_timeout),
    )
    with pytest.raises(Judge0UnavailableError, match="timed out"):
        await client_timeout.get_submission("tok-1")

