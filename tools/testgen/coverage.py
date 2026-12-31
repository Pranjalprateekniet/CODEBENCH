"""List problems with missing or skipped categories.

    apps/api/.venv/bin/python tools/testgen/coverage.py [--strict]

For every question it reports:
  MISSING  no testgen problem folder, no built suite, no ref.java / ref.cpp, or no
           wrong_too_slow.py without a NO_TOO_SLOW reason
  SKIPPED  problem slots listed in SKIP and NO_TOO_SLOW, with the reason given
  REPLACED engine slots whose input space was used up (e.g. a minimum that is also
           a public case), so the suite holds a random filler case instead
--strict exits 1 when anything is MISSING (for CI).
"""

import argparse
import json

import build  # sets up sys.path for the platform and shape imports
import engine


def expected_categories(problem):
    """The category each slot gets when nothing is skipped or replaced."""
    primary = problem.PARAMS[problem.PRIMARY]
    names = [primary.category_name(slot) for slot in engine.ENGINE_SLOTS]
    skip = getattr(problem, "SKIP", {})
    return names + [slot for slot in engine.PROBLEM_SLOTS if slot not in skip]


def report(slug):
    """Return (missing, skipped, replaced) lists for one question slug."""
    pdir = build.PROBLEMS / slug
    if not (pdir / "problem.py").is_file():
        return ["no problem folder"], [], []
    missing = [f"no {name}" for name in ("ref.java", "ref.cpp") if not (pdir / name).is_file()]
    problem = build.load_problem(slug)
    skipped = [f"{slot}: {why}" for slot, why in getattr(problem, "SKIP", {}).items()]
    if hasattr(problem, "NO_TOO_SLOW"):
        skipped.append(f"too-slow: {problem.NO_TOO_SLOW}")
    elif not (pdir / "wrong_too_slow.py").is_file():
        missing.append("no wrong_too_slow.py (or a NO_TOO_SLOW reason)")
    suite = build.SUITES / f"{slug}.json"
    if not suite.is_file():
        return missing + ["no built suite"], skipped, []
    present = {case["category"] for case in json.loads(suite.read_text())["private_cases"]}
    replaced = [name for name in expected_categories(problem) if name not in present]
    return missing, skipped, replaced


def main(argv=None):
    parser = argparse.ArgumentParser(description="Report test-suite category coverage.")
    parser.add_argument("--strict", action="store_true", help="exit 1 if anything is missing")
    args = parser.parse_args(argv)

    slugs = sorted(p.stem for p in build.QUESTIONS.glob("*.json"))
    missing_count = 0
    for slug in slugs:
        missing, skipped, replaced = report(slug)
        missing_count += bool(missing)
        print(f"{'MISSING' if missing else 'ok':8} {slug}")
        for label, items in (("MISSING", missing), ("SKIPPED", skipped), ("REPLACED", replaced)):
            for item in items:
                print(f"         {label:9} {item}")
    print(f"\n{len(slugs)} questions, {missing_count} with missing pieces")
    return 1 if args.strict and missing_count else 0


if __name__ == "__main__":
    raise SystemExit(main())
