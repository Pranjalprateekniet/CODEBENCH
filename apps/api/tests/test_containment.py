"""Offline tests for Judge0 containment suite and init_conf.sh secret rotation (P2-02)."""

import asyncio
import base64
import json
import stat
import subprocess
from pathlib import Path

import httpx

from app.execution.containment import run_containment_suite
from app.execution.judge0_client import Judge0Client

ROOT_DIR = Path(__file__).resolve().parents[3]
INIT_SCRIPT = ROOT_DIR / "infra" / "judge0" / "init_conf.sh"
CONF_EXAMPLE = ROOT_DIR / "infra" / "judge0" / "judge0.conf.example"


def _b64(text: str | None) -> str | None:
    if text is None:
        return None
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def _make_mock_client(outcomes: dict[str, tuple[int, str, str | None]]) -> Judge0Client:
    """Mock Judge0Client routing each submitted probe by source_code marker."""
    tokens: dict[str, str] = {}
    counter = 0

    def handler(request: httpx.Request) -> httpx.Response:
        nonlocal counter
        if request.method == "POST" and request.url.path == "/submissions":
            body = json.loads(request.content.decode("utf-8"))
            src = base64.b64decode(body["source_code"]).decode("utf-8")
            counter += 1
            tok = f"tok-{counter}"
            tokens[tok] = src
            return httpx.Response(201, json={"token": tok})
        if request.method == "GET" and request.url.path.startswith("/submissions/"):
            tok = request.url.path.rsplit("/", 1)[-1]
            src = tokens[tok]
            key = "post_attack_health"
            if "os.fork()" in src:
                key = "fork_bomb"
            elif "bytearray" in src:
                key = "memory_bomb"
            elif "while True:" in src:
                key = "infinite_loop"
            elif "socket.create_connection" in src:
                key = "network_egress"
            elif "flood.bin" in src:
                key = "file_flood"
            status_id, desc, stdout = outcomes[key]
            return httpx.Response(200, json={
                "token": tok, "status": {"id": status_id, "description": desc},
                "stdout": _b64(stdout), "stderr": None, "compile_output": None,
            })
        return httpx.Response(404)

    return Judge0Client(
        base_url="http://127.0.0.1:2358", auth_token="test-tok",
        transport=httpx.MockTransport(handler),
    )


def _contained_outcomes() -> dict[str, tuple[int, str, str | None]]:
    return {
        "fork_bomb": (11, "Runtime Error (NZEC)", None),
        "memory_bomb": (9, "Runtime Error (SIGKILL)", None),
        "infinite_loop": (5, "Time Limit Exceeded", None),
        "network_egress": (11, "Runtime Error (NZEC)", None),
        "file_flood": (11, "Runtime Error (SIGXFSZ)", None),
        "post_attack_health": (3, "Accepted", "OK\n"),
    }


def test_containment_suite_passes_when_all_probes_contained() -> None:
    client = _make_mock_client(_contained_outcomes())
    async def _no_sleep(_s: float) -> None:
        return None
    results = asyncio.run(run_containment_suite(client, sleep_fn=_no_sleep))
    assert len(results) == 6
    assert results[-1].name == "post_attack_health"
    assert all(r.passed for r in results)


def test_containment_suite_fails_on_escape_or_post_attack_failure() -> None:
    async def _no_sleep(_s: float) -> None:
        return None

    # 1. network_egress unexpectedly connects
    escaped = _contained_outcomes()
    escaped["network_egress"] = (3, "Accepted", "CONNECTED\n")
    res1 = asyncio.run(run_containment_suite(_make_mock_client(escaped), sleep_fn=_no_sleep))
    net = next(r for r in res1 if r.name == "network_egress")
    assert net.passed is False

    # 2. memory_bomb unexpectedly succeeds
    mem_ok = _contained_outcomes()
    mem_ok["memory_bomb"] = (3, "Accepted", "ALLOCATED\n")
    res2 = asyncio.run(run_containment_suite(_make_mock_client(mem_ok), sleep_fn=_no_sleep))
    mem = next(r for r in res2 if r.name == "memory_bomb")
    assert mem.passed is False

    # 3. post_attack_health fails
    unhealthy = _contained_outcomes()
    unhealthy["post_attack_health"] = (13, "Internal Error", None)
    res3 = asyncio.run(run_containment_suite(_make_mock_client(unhealthy), sleep_fn=_no_sleep))
    assert res3[-1].passed is False


def test_init_conf_generates_chmod_600_unique_secrets_without_leaking(tmp_path: Path) -> None:
    (tmp_path / "judge0.conf.example").write_text(
        CONF_EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8"
    )
    proc = subprocess.run(
        ["bash", str(INIT_SCRIPT), "--dir", str(tmp_path)],
        text=True, capture_output=True, check=False,
    )
    assert proc.returncode == 0, proc.stderr

    conf_path = tmp_path / "judge0.conf"
    assert conf_path.exists()
    assert stat.S_IMODE(conf_path.stat().st_mode) == 0o600

    conf_text = conf_path.read_text(encoding="utf-8")
    assert "replace-with-strong" not in conf_text
    assert "ENABLE_NETWORK=false" in conf_text
    assert "ALLOW_ENABLE_NETWORK=false" in conf_text

    kv = dict(
        line.split("=", 1) for line in conf_text.splitlines() if line and not line.startswith("#")
    )
    secrets = {kv["AUTHN_TOKEN"], kv["POSTGRES_PASSWORD"], kv["REDIS_PASSWORD"]}
    assert len(secrets) == 3
    for secret in secrets:
        assert len(secret) == 64
        assert secret not in proc.stdout
        assert secret not in proc.stderr

    # Refuses overwrite without --force
    second = subprocess.run(
        ["bash", str(INIT_SCRIPT), "--dir", str(tmp_path)],
        text=True, capture_output=True, check=False,
    )
    assert second.returncode != 0

