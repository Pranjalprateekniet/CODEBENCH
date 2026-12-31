"""Compile and run every suite's Java and C++ references locally, through the same
harness wrapper the judge uses (app.execution.harness.build_harness), and compare
their outputs with the bundle's expected values.

    apps/api/.venv/bin/python tools/testgen/check_refs.py [slug ...] [--strict]

The local validator only runs the Python reference, so this is where the other two
references meet the large generated inputs. C++ is built with UBSan so signed int
overflow fails loudly even when the printed output happens to match. Java cannot be
sanitized; an overflow there shows up as a mismatch. A missing compiler is reported
as SKIP; --strict turns SKIP into a failure.
"""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

import build  # sets up sys.path for the platform imports
from app.execution.harness import HarnessOutputError, build_harness, parse_harness_output
from app.execution.suite_schema import load_suite_file
from app.execution.verdicts import compare_outputs

# The judge (Judge0 C++ id 54, GCC 9) compiles without optimisation flags; -O1 only
# keeps the sanitizer build fast. UBSan aborts on the first undefined behaviour.
CXX = ["g++", "-std=gnu++17", "-O1", "-fsanitize=undefined", "-fno-sanitize-recover=undefined"]
TOOLS = {"cpp": ("g++",), "java": ("javac", "java")}
COMPILE_TIMEOUT, RUN_TIMEOUT = 180, 120  # local sanity check, not the judge's limits


def _commands(language):
    if language == "cpp":
        return "main.cpp", [*CXX, "main.cpp", "-o", "main"], ["./main"]
    return "Main.java", ["javac", "Main.java"], ["java", "Main"]


def run_reference(language, source, signature, inputs):
    """Return (outputs, None) or (None, error message)."""
    harness = build_harness(
        language=language, candidate_code=source, signature=signature, test_inputs=inputs
    )
    filename, compile_cmd, run_cmd = _commands(language)
    with tempfile.TemporaryDirectory(prefix=f"cb_ref_{language}_") as tmp:
        (Path(tmp) / filename).write_text(harness.source_code)
        done = subprocess.run(compile_cmd, cwd=tmp, capture_output=True, text=True,
                              timeout=COMPILE_TIMEOUT, check=False)
        if done.returncode != 0:
            return None, "compile error: " + done.stderr.strip()[-1500:]
        try:
            ran = subprocess.run(run_cmd, cwd=tmp, input=harness.stdin, capture_output=True,
                                 text=True, timeout=RUN_TIMEOUT, check=False)
        except subprocess.TimeoutExpired:
            return None, f"timed out after {RUN_TIMEOUT}s"
    if ran.returncode != 0:
        return None, f"runtime error (exit {ran.returncode}): " + ran.stderr.strip()[-1500:]
    try:
        return parse_harness_output(ran.stdout, harness.delimiter, len(inputs)), None
    except (HarnessOutputError, ValueError) as exc:
        return None, f"bad harness output: {exc}"


def _preview(value):
    text = repr(value)
    return text if len(text) <= 60 else text[:57] + "..."


def check_suite(slug):
    """Yield (language, status, detail) for one suite; status is OK, SKIP or FAIL."""
    bundle = load_suite_file(build.SUITES / f"{slug}.json")
    cases = [*bundle.public_cases, *bundle.private_cases]
    for language in ("cpp", "java"):
        source = bundle.reference_solutions.get(language)
        missing_tools = [t for t in TOOLS[language] if shutil.which(t) is None]
        if source is None:
            yield language, "SKIP", "no reference in bundle"
            continue
        if missing_tools:
            yield language, "SKIP", f"{', '.join(missing_tools)} not installed"
            continue
        outputs, error = run_reference(language, source, bundle.signature,
                                       [c.input for c in cases])
        if error:
            yield language, "FAIL", error
            continue
        bad = [
            f"{case.category}: expected {_preview(case.expected)}, got {_preview(out)}"
            for case, out in zip(cases, outputs, strict=True)
            if not compare_outputs(out, case.expected, bundle.comparator)
        ]
        yield language, ("FAIL" if bad else "OK"), "; ".join(bad) or f"{len(cases)} cases match"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Run Java/C++ references on every suite.")
    parser.add_argument("slugs", nargs="*", help="suites to check (default: all)")
    parser.add_argument("--strict", action="store_true", help="treat SKIP as failure")
    args = parser.parse_args(argv)
    slugs = args.slugs or sorted(p.stem for p in build.SUITES.glob("*.json"))

    failed = 0
    for slug in slugs:
        for language, status, detail in check_suite(slug):
            print(f"{status:4} {slug:33} {language:4} {detail}")
            failed += status == "FAIL" or (args.strict and status == "SKIP")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
