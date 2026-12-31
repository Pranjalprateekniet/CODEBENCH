# CodeBench test generator — design

Goal: add a new problem by writing one small Python file plus its solutions,
and get a full test-suite bundle (3 public + 14 private cases) that passes
the existing validator. Must scale to 1000+ problems.

## Scope

- Lives in `tools/testgen/`. Do not change anything under `apps/`
  (it counts toward the LOC cap and belongs to the platform).
- Supports only the wire types the platform has today:
  `int`, `boolean`, `String`, `int[]`, `double[]`, `int[][]`, `TreeNode`, `ListNode`.
  Adding wire types is a separate, later decision.
- Output must load with `TestSuiteBundle` and pass
  `python -m app.execution.validator`.

## Two layers

1. **Wire type**: how a value is stored in JSON. Fixed list above.
2. **Shape**: what a value means, how to generate it, and which categories
   make sense for it. Many shapes share one wire type. Examples:
   `Array(Int)` is `int[]`; `Permutation` is `int[]`; `Grid` and
   `EdgeList` are `int[][]`; `BinaryTree` and `Bst` are `TreeNode`.

New needs are added as new shapes. The engine never changes when a shape is added.

## Layout

```
tools/testgen/
  DESIGN.md
  shapes/            one file per shape family, all registered in registry.py
    registry.py
    sequence.py      slot logic shared by Array, Matrix and Str (keeps files < 200 lines)
    scalars.py       Int, Bool, Double, Str
    arrays.py        Array(elem), Permutation, Matrix(elem)
    ordered.py       SortedDistinct, Rotated(SortedDistinct)  (split from arrays.py for size)
    graphs.py        EdgeList (n + edges on int[][]), Grid
    intervals.py     Intervals ([start, end] pairs on int[][])
    ragged.py        Ragged (int lists of varying lengths on int[][])
    trees.py         BinaryTree, Bst (level-order with null)
    lists.py         LinkedList
  engine.py          builds the 17 inputs for one problem
  build.py           CLI: python build.py <slug> [--all]
  render.py          bundle -> JSON text, one case per line (split from build.py for size)
  coverage.py        lists problems with missing or skipped categories
  ruff.toml          lint config (excludes the verbatim solution files)
  tests/             pytest suite: shapes, engine/build gates, every problem
  problems/<slug>/
    problem.py
    ref.py  ref.java  ref.cpp
    brute.py
    wrong_<label>.py     at least 2
```

The signature comes from `content/questions/<slug>.json`. Do not duplicate it.

## Shape interface

Every shape implements the same small interface:

```python
class Shape:
    wire_type = "int[]"

    def generate(self, slot, rng):
        """Return a value for one of the 11 engine slots (see below)."""

    def generate_small(self, rng):
        """Random small value for brute-force inputs."""

    def is_valid(self, value):
        """True if value respects this shape's constraints."""

    def category_name(self, slot):
        """Label stored in the bundle, e.g. 'left_skewed' for a tree's sorted_asc slot."""
```

Containers compose: `Array(Int(-10**9, 10**9), length=(1, 10**5))`.

## Problem file

```python
# problems/pair-sum-indices/problem.py
COMPARATOR = "unordered"
PRIMARY = "nums"            # the param that drives the category
PARAMS = {
    "nums": Array(Int(-10**9, 10**9), length=(2, 10**4)),
    "target": Int(-10**9, 10**9),
}
SKIP = {"no_answer": "exactly one answer is guaranteed"}

def repair(args, rng):      # optional: make args satisfy the guarantee
    ...
    return args

def special(category, rng): # optional: no_answer / boundary_answer / anti_greedy
    ...

def is_valid(args):         # required: checks the problem's own guarantees
    ...

PUBLIC = [                  # 3 hand-picked small cases
    [[2, 7, 11, 15], 9],
    [[3, 2, 4], 6],
    [[3, 3], 6],
]
```

A problem with no guarantees has no hooks: just `PARAMS`, `is_valid` and `PUBLIC`.

## The 14 private slots

Engine slots (filled by the PRIMARY param's shape; other params are random
within their limits, then `repair` runs):

min, small_nontrivial, all_equal, sorted_asc, sorted_desc, zeros_negatives,
random_a, random_b, max_random, max_values, max_worst_case

A shape where a slot is meaningless maps it to its own equivalent
(trees: sorted_asc becomes left_skewed, sorted_desc becomes right_skewed).

Problem slots (need `special()` or an entry in `SKIP`):

no_answer, boundary_answer, anti_greedy

A skipped slot is filled with another distinct engine case, so every
suite always has exactly 14 private cases.

## Build pipeline (build.py)

1. Load question JSON (signature) and problem.py.
2. Engine produces 14 private inputs; `repair` and `special` run.
3. Every input must pass the shape's `is_valid` and the problem's `is_valid`.
4. Remove duplicates using `canonical_input_key`; regenerate on collision.
5. Run `ref.py` on every input to get `expected`. Never type outputs by hand.
6. Produce ~50 brute-force inputs with `generate_small`.
7. Assemble the bundle, validate with `TestSuiteBundle`, write
   `content/test_suites/<slug>.json`.
8. Run the existing validator on it.

Hard gates: the build fails and writes nothing if any check fails.

## Rules

- Deterministic: seed the RNG from slug + slot, so rebuilding gives identical
  files and git diffs stay readable.
- Python references must be iterative (deep trees and lists would hit the
  recursion limit).
- `MAX_N` defaults to the constraint; the build warns if a bundle exceeds 2 MB.
- Before building, read the validator and its runner to learn what `small`
  controls and how `TreeNode`/`ListNode` are serialized, and follow that.
- Plain readable Python: short functions, no metaprogramming, comments
  explain why.

## Milestones (stop for review after each)

1. Registry, scalar and array shapes, engine, build. Prove it on
   `longest-unique-telemetry-window` (no guarantees, so no hooks).
2. Hooks. Prove on `pair-sum-indices` (repair) and `rotated-log-search`
   (special shape).
3. Tree, linked list, graph shapes. Prove on `binary-tree-level-averages`,
   `reverse-linked-batches`, `course-prereq-schedule`.
4. Migrate the remaining existing problems; add `coverage.py`.

## Running

Use the API virtualenv (it has pydantic and the validator):

```
apps/api/.venv/bin/python tools/testgen/build.py <slug>     # build one suite
apps/api/.venv/bin/python tools/testgen/build.py --all      # every problem
apps/api/.venv/bin/python tools/testgen/build.py --all --check  # CI: files up to date
apps/api/.venv/bin/python -m pytest tools/testgen/tests
apps/api/.venv/bin/python tools/testgen/coverage.py [--strict]
apps/api/.venv/bin/python tools/testgen/check_refs.py [slug ...]  # Java/C++ refs via the harness
apps/api/.venv/bin/ruff check tools/testgen
```

## Implementation notes (what the validator taught us)

- The validator runs all 17 cases in ONE Python subprocess with a 2.5 s
  timeout, so a whole suite (including the three max-size cases) must solve
  in well under 2.5 s with the Python reference.
- `small: true` marks the cases the brute-force oracle is checked against.
  A case is small when every list/string argument has length <= `BRUTE_MAX_N`
  (default 10, a problem may override it), or when the problem's optional
  `is_small(args)` says so (coin-step: its brute force recurses on `amount`).
- The local validator only executes the Python reference. `check_refs.py`
  compiles `ref.java` / `ref.cpp` with the judge's harness wrapper (C++ under
  UBSan, so signed overflow aborts) and compares them on every case; a
  missing compiler is reported as SKIP.

## Decisions made while building (additions to the design above)

- **Hooks.** Optional problem functions, all called by the engine:
  `repair(args, rng)` runs on every engine-slot and brute-force input (never on
  `special()` output); `special(category, rng)` builds a whole input for an
  unskipped problem slot; `is_small(args)` overrides the small rule;
  `is_fair(args)` rejects generated (not public) inputs whose correct answer
  is not unique under the comparator (for an `exact` problem that accepts
  several answers). No current problem needs it: course-prereq now asks for
  the lexicographically smallest order, which is unique.
- **Multi-param shapes.** A shape may feed several adjacent params when their
  values depend on each other: `PARAMS = {("numCourses", "prerequisites"):
  EdgeList(...)}`, `PRIMARY = ("numCourses", "prerequisites")`. Its
  `wire_type` is a tuple, one entry per param.
- **MAX_N** is a shape argument (`Array(..., max_n=MAX_N)`). It caps the
  `max_*` slots except `max_worst_case`, which always uses the full
  constraint, so each suite keeps one full-size stress case that times out
  slow solutions while the bundle stays under 2 MB.
- **`medium=`** on `Array`/`Str` sets the length of the mid-size slots
  (default 1000; edit-distance uses 100 so its O(m*n) reference fits the 2.5 s budget).
- **Secondary params** follow the slot only in `small_nontrivial` (a small
  case must be small in every param); otherwise they are random.
- **Exhausted slots.** If a slot cannot produce an input distinct from the
  ones already used (e.g. course-prereq's only minimum, `[1, []]`, is a public
  case), it gets a random filler case instead (`random_c` ...).
  `coverage.py` lists these as REPLACED.
- **too-slow.** Every problem has `wrong_too_slow.py`: a correct but naive
  solution the 2.5 s limit must reject (usually on `max_worst_case`). If the
  constraints make that impossible, `problem.py` says why in `NO_TOO_SLOW`
  instead; `coverage.py` reports problems with neither as MISSING.
- **Answer balance gate.** The build fails if one expected value answers
  more than half of the 14 private cases (a constant-returning solution would
  otherwise pass most of them). When random inputs almost always give the same
  answer, `repair` rebalances it (brackets: about half valid; coins: most amounts
  reachable). Comments in each `problem.py` say why.
