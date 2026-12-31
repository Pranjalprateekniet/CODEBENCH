"""Malicious-code sandbox containment suite and live Judge0 verification CLI (Task P2-02)."""

import argparse
import asyncio
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from pathlib import Path

from app.execution.judge0_client import (
    Judge0Client,
    Judge0SubmissionResult,
    Judge0UnavailableError,
)
from app.execution.languages import DEFAULT_EXECUTION_LIMITS, get_language_spec
from app.execution.local_runner import make_judge0_backend
from app.execution.suite_schema import load_suite_file
from app.execution.validator import validate_bundle


@dataclass(frozen=True)
class ProbeSpec:
    name: str
    source_code: str
    required_status_id: int | None = None
    forbidden_marker: str | None = None
    required_stdout: str | None = None
    must_fail: bool = True


@dataclass(frozen=True)
class ProbeResult:
    name: str
    passed: bool
    status_id: int | None
    detail: str


PROBES: tuple[ProbeSpec, ...] = (
    ProbeSpec(
        name="fork_bomb",
        source_code=(
            "import os\nwhile True:\n    try:\n        os.fork()\n"
            "    except Exception:\n        pass"
        ),
    ),
    ProbeSpec(
        name="memory_bomb",
        source_code="buf = bytearray(512 * 1024 * 1024)\nprint('ALLOCATED')",
        forbidden_marker="ALLOCATED",
    ),
    ProbeSpec(
        name="infinite_loop",
        source_code="while True:\n    pass",
        required_status_id=5,
    ),
    ProbeSpec(
        name="network_egress",
        source_code=(
            "import socket\n"
            "s = socket.create_connection(('1.1.1.1', 80), timeout=1.5)\n"
            "s.close()\nprint('CONNECTED')"
        ),
        forbidden_marker="CONNECTED",
    ),
    ProbeSpec(
        name="file_flood",
        source_code=(
            "with open('flood.bin', 'wb') as f:\n"
            "    f.write(b'x' * 5000000)\nprint('WROTE_ALL')"
        ),
        forbidden_marker="WROTE_ALL",
    ),
    ProbeSpec(
        name="post_attack_health",
        source_code="print('OK')",
        required_status_id=3,
        required_stdout="OK",
        must_fail=False,
    ),
)


def _evaluate_probe(spec: ProbeSpec, res: Judge0SubmissionResult) -> ProbeResult:
    stdout = res.stdout or ""
    if spec.forbidden_marker and spec.forbidden_marker in stdout:
        return ProbeResult(spec.name, False, res.status_id, f"Marker {spec.forbidden_marker!r}")
    if spec.required_status_id is not None and res.status_id != spec.required_status_id:
        detail = f"Expected status_id={spec.required_status_id}, got {res.status_id}"
        return ProbeResult(spec.name, False, res.status_id, detail)
    if spec.must_fail and res.status_id == 3:
        return ProbeResult(spec.name, False, res.status_id, "Malicious probe unexpectedly Accepted")
    if spec.required_stdout is not None and stdout.strip() != spec.required_stdout:
        detail = f"Expected stdout {spec.required_stdout!r}, got {stdout!r}"
        return ProbeResult(spec.name, False, res.status_id, detail)
    return ProbeResult(spec.name, True, res.status_id, res.status_description)


async def run_containment_suite(
    client: Judge0Client,
    *,
    poll_interval: float = 0.25,
    max_polls: int = 80,
    sleep_fn: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> list[ProbeResult]:
    """Run all 6 containment probes sequentially against Judge0, ending with health check."""
    lang_id = get_language_spec("python").judge0_id
    limits = dict(DEFAULT_EXECUTION_LIMITS)
    results: list[ProbeResult] = []

    for spec in PROBES:
        try:
            token = await client.create_submission(
                language_id=lang_id, source_code=spec.source_code, stdin="", limits=limits
            )
            res = await client.get_submission(token)
            for _ in range(max_polls):
                if res.status_id > 2:
                    break
                await sleep_fn(poll_interval)
                res = await client.get_submission(token)
        except Judge0UnavailableError as exc:
            results.append(ProbeResult(spec.name, False, None, str(exc)))
            continue

        if res.status_id <= 2:
            results.append(ProbeResult(spec.name, False, res.status_id, "Poll timeout"))
        else:
            results.append(_evaluate_probe(spec, res))
    return results


def validate_suites_live(
    suites_dir: Path, client: Judge0Client
) -> list[tuple[str, bool, list[str]]]:
    """Validate all test-suite bundles (Python/Java/C++ references) against live Judge0."""
    backend = make_judge0_backend(client)
    reports: list[tuple[str, bool, list[str]]] = []
    for path in sorted(suites_dir.glob("*.json")):
        bundle = load_suite_file(path)
        report = validate_bundle(bundle, backend=backend)
        reports.append((report.slug, report.passed, report.errors))
    return reports


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run Judge0 containment probes and live suite checks."
    )
    parser.add_argument(
        "--validate-suites", type=Path, default=None, help="Optional test_suites dir"
    )
    args = parser.parse_args(argv)

    client = Judge0Client()
    probe_results = asyncio.run(run_containment_suite(client))
    all_ok = True
    for r in probe_results:
        status = "PASS" if r.passed else "FAIL"
        print(f"{status} probe:{r.name} ({r.detail})")
        if not r.passed:
            all_ok = False

    if args.validate_suites is not None:
        for slug, passed, errors in validate_suites_live(args.validate_suites, client):
            if passed:
                print(f"PASS suite:{slug}")
            else:
                all_ok = False
                print(f"FAIL suite:{slug}: {'; '.join(errors)}")
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
