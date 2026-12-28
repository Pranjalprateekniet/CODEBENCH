#!/usr/bin/env python3
"""Check non-blank, non-comment LOC limits under apps/."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
APPS_DIR = ROOT / "apps"
MAX_FILE_LOC = 250
MAX_TOTAL_LOC = 9500

CODE_EXTS = {".py", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".css"}
SKIP_DIRS = {"node_modules", ".next", "out", ".venv", "venv", "__pycache__", ".pytest_cache", ".ruff_cache"}
COMMENT_PREFIXES = ("#", "//", "/*", "*", "*/")


def count_loc(path: Path) -> int:
    """Count non-blank, non-comment lines in a source file."""
    count = 0
    in_block = False
    for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line:
            continue
        if in_block:
            if "*/" in line:
                in_block = False
            continue
        if line.startswith("/*"):
            if "*/" not in line:
                in_block = True
            continue
        if line.startswith(COMMENT_PREFIXES):
            continue
        count += 1
    return count


def iter_source_files(base: Path) -> list[Path]:
    files: list[Path] = []
    if not base.exists():
        return files
    for path in sorted(base.rglob("*")):
        if not path.is_file() or path.suffix not in CODE_EXTS:
            continue
        if any(part in SKIP_DIRS for part in path.relative_to(base).parts):
            continue
        files.append(path)
    return files


def main() -> int:
    files = iter_source_files(APPS_DIR)
    total = 0
    violations: list[tuple[Path, int]] = []

    for path in files:
        loc = count_loc(path)
        total += loc
        if loc > MAX_FILE_LOC:
            violations.append((path, loc))

    print(f"Scanned {len(files)} file(s) under apps/ — total LOC: {total} / {MAX_TOTAL_LOC}")

    failed = False
    for path, loc in violations:
        print(f"FAIL: {path.relative_to(ROOT)} has {loc} LOC (max {MAX_FILE_LOC})")
        failed = True
    if total > MAX_TOTAL_LOC:
        print(f"FAIL: total apps/ LOC {total} exceeds limit {MAX_TOTAL_LOC}")
        failed = True

    if failed:
        return 1
    print("PASS: All LOC checks passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

