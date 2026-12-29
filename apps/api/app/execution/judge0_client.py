"""Thin async httpx client for Judge0 CE 1.13.1."""

import base64
from typing import Any

import httpx
from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class Judge0UnavailableError(RuntimeError):
    """Raised when Judge0 cannot be reached or returns a 5xx response."""


class _Judge0Settings(BaseSettings):
    judge0_url: str = "http://127.0.0.1:2358"
    judge0_auth_token: str = ""
    judge0_timeout_sec: float = 10.0
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


class Judge0SubmissionResult(BaseModel):
    token: str
    status_id: int
    status_description: str
    stdout: str | None = None
    stderr: str | None = None
    compile_output: str | None = None
    message: str | None = None
    time: str | None = None
    memory: int | None = None


def _b64_encode(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def _b64_decode(raw: str | None) -> str | None:
    if raw is None:
        return None
    data = base64.b64decode(raw.encode("ascii"), validate=False)
    return data.decode("utf-8", errors="replace")


class Judge0Client:
    """Async Judge0 HTTP client with base64 encoding and X-Auth-Token support."""

    def __init__(
        self,
        base_url: str | None = None,
        auth_token: str | None = None,
        timeout_sec: float | None = None,
        transport: httpx.AsyncBaseTransport | None = None,
    ) -> None:
        cfg = _Judge0Settings()
        self.base_url = (base_url if base_url is not None else cfg.judge0_url).rstrip("/")
        self.auth_token = auth_token if auth_token is not None else cfg.judge0_auth_token
        self.timeout_sec = timeout_sec if timeout_sec is not None else cfg.judge0_timeout_sec
        self._transport = transport

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.auth_token:
            headers["X-Auth-Token"] = self.auth_token
        return headers

    def _client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(
            base_url=self.base_url,
            headers=self._headers(),
            timeout=self.timeout_sec,
            transport=self._transport,
        )

    async def _request(self, method: str, path: str, **kwargs: Any) -> httpx.Response:
        try:
            async with self._client() as client:
                resp = await client.request(method, path, **kwargs)
        except httpx.RequestError as exc:
            raise Judge0UnavailableError(f"Judge0 request failed: {exc}") from exc
        if resp.status_code >= 500:
            raise Judge0UnavailableError(f"Judge0 server error: HTTP {resp.status_code}")
        resp.raise_for_status()
        return resp

    async def health_check(self) -> bool:
        """Return True if Judge0 responds 200 on /about."""
        resp = await self._request("GET", "/about")
        return resp.status_code == 200

    async def create_submission(
        self,
        *,
        language_id: int,
        source_code: str,
        stdin: str = "",
        limits: dict[str, Any] | None = None,
    ) -> str:
        """Submit code with base64_encoded=true and return the submission token."""
        payload: dict[str, Any] = {
            "language_id": language_id,
            "source_code": _b64_encode(source_code),
            "stdin": _b64_encode(stdin),
        }
        if limits:
            payload.update(limits)
        resp = await self._request(
            "POST",
            "/submissions",
            params={"base64_encoded": "true", "wait": "false"},
            json=payload,
        )
        return str(resp.json()["token"])

    async def get_submission(self, token: str) -> Judge0SubmissionResult:
        """Fetch and safely base64-decode a submission result."""
        resp = await self._request(
            "GET",
            f"/submissions/{token}",
            params={"base64_encoded": "true"},
        )
        data = resp.json()
        status_obj = data.get("status") or {}
        return Judge0SubmissionResult(
            token=str(data.get("token", token)),
            status_id=int(status_obj.get("id", 0)),
            status_description=str(status_obj.get("description", "")),
            stdout=_b64_decode(data.get("stdout")),
            stderr=_b64_decode(data.get("stderr")),
            compile_output=_b64_decode(data.get("compile_output")),
            message=_b64_decode(data.get("message")),
            time=data.get("time"),
            memory=data.get("memory"),
        )

