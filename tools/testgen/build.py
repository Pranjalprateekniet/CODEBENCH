"""CLI: build content/test_suites/<slug>.json from tools/testgen/problems/<slug>/.

    apps/api/.venv/bin/python tools/testgen/build.py <slug> [--check]
    apps/api/.venv/bin/python tools/testgen/build.py --all [--check]

Every step is a hard gate: on any failure nothing is written. --check builds in
memory and fails if the committed file differs."""

import argparse
import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
# The platform code is imported, never copied, so the bundle format cannot drift.
sys.path[:0] = [str(HERE), str(ROOT / "apps" / "api")]

import engine  # noqa: E402
from app.execution.local_runner import run_python_subprocess  # noqa: E402
from app.execution.suite_schema import VALID_COMPARATORS, TestSuiteBundle  # noqa: E402
from app.execution.validator import validate_bundle  # noqa: E402
from shapes.registry import check_shape  # noqa: E402

QUESTIONS = ROOT / "content" / "questions"
SUITES = ROOT / "content" / "test_suites"
PROBLEMS = HERE / "problems"
REF_TIMEOUT = 30.0               # generous: expected outputs are computed once, offline
SIZE_WARN = 2 * 1024 * 1024
PUBLIC_COUNT, PRIVATE_COUNT = 3, 14


class BuildError(Exception):
    """A hard gate failed; nothing was written."""


def load_problem(slug):
    path = PROBLEMS / slug / "problem.py"
    if not path.is_file():
        raise BuildError(f"missing {path}")
    spec = importlib.util.spec_from_file_location(f"problem_{slug.replace('-', '_')}", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def check_problem(problem, signature):
    """The problem file must agree with the question's signature (the single source)."""
    wire = {p["name"]: p["type"] for p in signature["params"]}
    names = engine.param_names(problem)
    if names != list(wire):
        raise BuildError(f"PARAMS {names} != signature params {list(wire)}")
    for key, shape in problem.PARAMS.items():
        expected = tuple(wire[k] for k in key) if isinstance(key, tuple) else wire[key]
        try:
            check_shape(key, shape, expected)
        except ValueError as exc:
            raise BuildError(str(exc)) from exc
    if problem.PRIMARY not in problem.PARAMS:
        raise BuildError(f"PRIMARY '{problem.PRIMARY}' is not a param")
    if getattr(problem, "COMPARATOR", "exact") not in VALID_COMPARATORS:
        raise BuildError(f"unknown COMPARATOR {problem.COMPARATOR!r}")
    if len(problem.PUBLIC) != PUBLIC_COUNT:
        raise BuildError(f"PUBLIC must have exactly {PUBLIC_COUNT} cases")
    for args in problem.PUBLIC:
        error = engine.check_args(problem, args)
        if error:
            raise BuildError(f"public case: {error}")


def read_sources(pdir):
    """Reference solutions, brute force and wrong solutions from the problem folder."""
    exts = {"python": "py", "java": "java", "cpp": "cpp"}
    refs = {lang: pdir / f"ref.{ext}" for lang, ext in exts.items()}
    missing = [p.name for p in (refs["python"], pdir / "brute.py") if not p.is_file()]
    wrongs = sorted(pdir.glob("wrong_*.py"))
    if missing or len(wrongs) < 2:
        raise BuildError(f"{pdir.name}: need ref.py, brute.py, >= 2 wrong_*.py; missing {missing}")
    for lang in ("java", "cpp"):
        if not refs[lang].is_file():
            print(f"WARN {pdir.name}: no {refs[lang].name}", file=sys.stderr)
    return {
        "refs": {lang: p.read_text() for lang, p in refs.items() if p.is_file()},
        "brute": (pdir / "brute.py").read_text(),
        # wrong_resets_left.py -> label "resets-left"
        "wrongs": [(p.stem[len("wrong_"):].replace("_", "-"), p.read_text()) for p in wrongs],
    }


def run_reference(source, signature, inputs):
    outcome = run_python_subprocess("python", source, signature, inputs, REF_TIMEOUT)
    if outcome.verdict != "Accepted" or outcome.outputs is None:
        raise BuildError(f"ref.py failed: {outcome.verdict}: {outcome.error}")
    return outcome.outputs


def assemble(slug, signature, problem, sources):
    public = [(args, "example") for args in problem.PUBLIC]
    private = engine.private_inputs(problem, slug, problem.PUBLIC)
    inputs = [args for args, _ in public + private]
    expected = run_reference(sources["refs"]["python"], signature, inputs)

    def entries(cases, outputs):
        return [
            {"input": args, "expected": out, "category": cat,
             "small": engine.is_small(problem, args)}
            for (args, cat), out in zip(cases, outputs, strict=True)
        ]

    return TestSuiteBundle.model_validate({
        "slug": slug,
        "signature": signature,
        "comparator": getattr(problem, "COMPARATOR", "exact"),
        "public_cases": entries(public, expected[:PUBLIC_COUNT]),
        "private_cases": entries(private, expected[PUBLIC_COUNT:]),
        "reference_solutions": sources["refs"],
        "brute_force": {
            "language": "python",
            "source": sources["brute"],
            "generated_inputs": engine.brute_inputs(problem, slug, inputs),
        },
        "wrong_solutions": [
            {"label": label, "language": "python", "source": src}
            for label, src in sources["wrongs"]
        ],
    })


def render(bundle):
    """Indented JSON with one test case per line, like the hand-written suites."""
    data = bundle.model_dump(mode="json")
    inline = []

    def hold(value):
        inline.append(json.dumps(value, separators=(", ", ": ")))
        return f"@@INLINE{len(inline) - 1}@@"

    data["signature"]["params"] = [hold(p) for p in data["signature"]["params"]]
    for key in ("public_cases", "private_cases"):
        data[key] = [hold(c) for c in data[key]]
    brute = data["brute_force"]
    brute["generated_inputs"] = [hold(i) for i in brute["generated_inputs"]]
    text = json.dumps(data, indent=2)
    # The quoted placeholder cannot occur inside a JSON string: inner quotes are escaped.
    for i, raw in enumerate(inline):
        text = text.replace(f'"@@INLINE{i}@@"', raw, 1)
    return text + "\n"


def build(slug):
    """Run every gate and return the rendered bundle text (does not write)."""
    question = json.loads((QUESTIONS / f"{slug}.json").read_text())
    problem = load_problem(slug)
    check_problem(problem, question["signature"])
    bundle = assemble(slug, question["signature"], problem, read_sources(PROBLEMS / slug))
    if len(bundle.private_cases) != PRIVATE_COUNT:
        raise BuildError(f"expected {PRIVATE_COUNT} private cases, got {len(bundle.private_cases)}")
    text = render(bundle)
    if TestSuiteBundle.model_validate_json(text).model_dump() != bundle.model_dump():
        raise BuildError("rendered JSON does not round-trip")
    report = validate_bundle(bundle)  # the same publish gate as `python -m app.execution.validator`
    if not report.passed:
        raise BuildError("validator: " + "; ".join(report.errors))
    if len(text.encode()) > SIZE_WARN:
        print(f"WARN {slug}: bundle is {len(text.encode()) // 1024} KB (> 2 MB)", file=sys.stderr)
    return text


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build CodeBench test-suite bundles.")
    parser.add_argument("slug", nargs="?", help="problem folder name under problems/")
    parser.add_argument("--all", action="store_true", help="build every problem")
    parser.add_argument("--check", action="store_true", help="fail if committed files differ")
    args = parser.parse_args(argv)
    if bool(args.slug) == args.all:
        parser.error("give a slug or --all")
    slugs = sorted(p.name for p in PROBLEMS.iterdir() if p.is_dir()) if args.all else [args.slug]

    failed = False
    for slug in slugs:
        target = SUITES / f"{slug}.json"
        try:
            text = build(slug)
        except (BuildError, engine.EngineError) as exc:
            print(f"FAIL {slug}: {exc}")
            failed = True
            continue
        if args.check:
            same = target.is_file() and target.read_text() == text
            print(f"{'OK' if same else 'STALE'} {slug}")
            failed = failed or not same
        else:
            target.write_text(text)
            print(f"WROTE {target.relative_to(ROOT)}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
