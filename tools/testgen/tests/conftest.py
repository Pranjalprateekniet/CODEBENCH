"""Put tools/testgen and apps/api on sys.path, the same way build.py does."""

import sys
from pathlib import Path

TESTGEN = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(TESTGEN), str(TESTGEN.parent.parent / "apps" / "api")]
