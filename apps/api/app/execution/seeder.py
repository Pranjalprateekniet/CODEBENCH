"""Idempotent CLI seeder for validated content/test_suites/*.json bundles (P2-09)."""

import argparse
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.db.execution_models import ReferenceSolution, TestCase
from app.db.models import Question
from app.db.session import SessionLocal
from app.execution.suite_schema import TestSuiteBundle, load_suite_file
from app.execution.validator import validate_bundle

_PARENTS = Path(__file__).resolve().parents
DEFAULT_SUITES_DIR = (_PARENTS[4] if len(_PARENTS) > 4 else Path("/")) / "content" / "test_suites"


@dataclass
class SeedStats:
    suites_processed: int = 0
    test_cases_written: int = 0
    references_upserted: int = 0


def seed_bundle(
    db: Session,
    bundle: TestSuiteBundle,
    stats: SeedStats,
    *,
    validate: bool = True,
) -> None:
    """Validate (by default) and idempotently upsert test cases and reference solutions."""
    if validate:
        report = validate_bundle(bundle)
        if not report.passed:
            raise ValueError(f"Publish gate failed for '{bundle.slug}': {'; '.join(report.errors)}")

    question = db.scalar(select(Question).where(Question.slug == bundle.slug))
    if question is None or question.current_version_id is None:
        raise LookupError(f"Question '{bundle.slug}' with current_version_id not found in DB")
    version_id = question.current_version_id

    db.execute(delete(TestCase).where(TestCase.version_id == version_id))
    for visibility, cases in (("public", bundle.public_cases), ("private", bundle.private_cases)):
        for ordinal, case in enumerate(cases, start=1):
            db.add(
                TestCase(
                    version_id=version_id,
                    visibility=visibility,
                    ordinal=ordinal,
                    input_json=case.input,
                    expected_json=case.expected,
                    comparator=bundle.comparator,
                    category=case.category,
                )
            )
            stats.test_cases_written += 1

    now = datetime.now(UTC)
    for lang, source in bundle.reference_solutions.items():
        existing = db.scalar(
            select(ReferenceSolution).where(
                ReferenceSolution.version_id == version_id,
                ReferenceSolution.language == lang,
            )
        )
        if existing is None:
            db.add(
                ReferenceSolution(
                    version_id=version_id,
                    language=lang,
                    source=source,
                    validated_at=now if validate else None,
                )
            )
        else:
            existing.source = source
            if validate:
                existing.validated_at = now
        stats.references_upserted += 1

    stats.suites_processed += 1


def seed_directory(
    db: Session,
    suites_dir: Path,
    *,
    validate: bool = True,
) -> SeedStats:
    """Load, validate, and idempotently seed all *.json bundles in suites_dir."""
    files = sorted(suites_dir.glob("*.json"))
    if not files:
        raise FileNotFoundError(f"No test-suite JSON files found in {suites_dir}")

    stats = SeedStats()
    for path in files:
        bundle = load_suite_file(path)
        seed_bundle(db, bundle, stats, validate=validate)
    db.commit()
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Seed CodeBench test cases and reference solutions."
    )
    parser.add_argument(
        "suites_dir",
        nargs="?",
        type=Path,
        default=DEFAULT_SUITES_DIR,
        help="Directory containing test-suite JSON bundles",
    )
    parser.add_argument(
        "--skip-validate",
        action="store_true",
        help="Skip differential publish-gate validation (for unit tests only)",
    )
    args = parser.parse_args(argv)

    with SessionLocal() as db:
        stats = seed_directory(db, args.suites_dir, validate=not args.skip_validate)
    print(f"Seed complete: {stats}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
