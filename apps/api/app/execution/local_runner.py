"""Pluggable execution backends for test-suite validation (local Python + Judge0)."""

import asyncio
import json
import subprocess
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from app.execution.harness import HarnessOutputError, build_harness, parse_harness_output
from app.execution.judge0_client import Judge0Client, Judge0UnavailableError
from app.execution.languages import DEFAULT_EXECUTION_LIMITS, get_language_spec
from app.execution.verdicts import RunVerdict, map_judge0_status


@dataclass(frozen=True)
class ExecutionOutcome:
    """Normalized execution result returned by local or Judge0 backends."""

    verdict: RunVerdict
    outputs: list[Any] | None = None
    error: str | None = None


ExecutionBackend = Callable[
    [str, str, dict[str, Any], list[list[Any]], float],
    ExecutionOutcome,
]


def run_python_subprocess(
    language: str,
    source: str,
    signature: dict[str, Any],
    inputs: list[list[Any]],
    timeout_sec: float = 2.5,
) -> ExecutionOutcome:
    """Execute Python candidate code via the real harness in a bounded subprocess."""
    if language != "python":
        raise ValueError(f"Local subprocess runner only supports 'python', got '{language}'")

    bundle = build_harness(
        language="python",
        candidate_code=source,
        signature=signature,
        test_inputs=inputs,
    )
    with TemporaryDirectory(prefix="cb_val_") as tmpdir:
        script_path = Path(tmpdir) / "main.py"
        script_path.write_text(bundle.source_code, encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, str(script_path)],
                input=bundle.stdin,
                text=True,
                capture_output=True,
                timeout=timeout_sec,
                cwd=tmpdir,
                check=False,
            )
        except subprocess.TimeoutExpired:
            return ExecutionOutcome(
                verdict="Time Limit Exceeded",
                error=f"Python subprocess exceeded {timeout_sec:.1f}s timeout",
            )

    if proc.returncode != 0:
        err = (proc.stderr or f"Subprocess exited with code {proc.returncode}").strip()
        return ExecutionOutcome(verdict="Runtime Error", error=err)

    try:
        outputs = parse_harness_output(proc.stdout, bundle.delimiter, len(inputs))
    except (HarnessOutputError, json.JSONDecodeError) as exc:
        return ExecutionOutcome(verdict="Runtime Error", error=str(exc))

    return ExecutionOutcome(verdict="Accepted", outputs=outputs)


def make_judge0_backend(
    client: Judge0Client,
    *,
    poll_interval: float = 0.25,
    max_polls: int = 40,
) -> ExecutionBackend:
    """Build a synchronous ExecutionBackend backed by Judge0Client for Java/C++/Python."""

    async def _execute(
        language: str,
        source: str,
        signature: dict[str, Any],
        inputs: list[list[Any]],
        timeout_sec: float,
    ) -> ExecutionOutcome:
        spec = get_language_spec(language)
        bundle = build_harness(
            language=language,
            candidate_code=source,
            signature=signature,
            test_inputs=inputs,
        )
        limits = dict(DEFAULT_EXECUTION_LIMITS)
        limits["cpu_time_limit"] = min(
            timeout_sec, float(DEFAULT_EXECUTION_LIMITS["cpu_time_limit"])
        )
        try:
            token = await client.create_submission(
                language_id=spec.judge0_id,
                source_code=bundle.source_code,
                stdin=bundle.stdin,
                limits=limits,
            )
            result = await client.get_submission(token)
            for _ in range(max_polls):
                if result.status_id > 2:
                    break
                await asyncio.sleep(poll_interval)
                result = await client.get_submission(token)
        except Judge0UnavailableError as exc:
            return ExecutionOutcome(verdict="Internal Error", error=str(exc))

        if result.status_id <= 2:
            return ExecutionOutcome(verdict="Time Limit Exceeded", error="Judge0 poll timeout")

        mapped = map_judge0_status(result.status_id)
        if mapped is not None:
            err = result.compile_output or result.stderr or result.message or mapped
            return ExecutionOutcome(verdict=mapped, error=err.strip())

        try:
            outputs = parse_harness_output(result.stdout or "", bundle.delimiter, len(inputs))
        except (HarnessOutputError, json.JSONDecodeError) as exc:
            return ExecutionOutcome(verdict="Runtime Error", error=str(exc))
        return ExecutionOutcome(verdict="Accepted", outputs=outputs)

    def _backend(
        language: str,
        source: str,
        signature: dict[str, Any],
        inputs: list[list[Any]],
        timeout_sec: float = 2.5,
    ) -> ExecutionOutcome:
        return asyncio.run(_execute(language, source, signature, inputs, timeout_sec))

    return _backend

