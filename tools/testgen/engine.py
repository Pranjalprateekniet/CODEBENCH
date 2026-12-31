"""Builds the 14 private inputs and the brute-force inputs for one problem.

The engine only knows slots and the shape interface; it never changes when a
shape is added. Every RNG is seeded from slug + slot (+ attempt), so a rebuild
produces byte-identical inputs.
"""

import random

from app.execution.suite_schema import canonical_input_key

ENGINE_SLOTS = (
    "min", "small_nontrivial", "all_equal", "sorted_asc", "sorted_desc",
    "zeros_negatives", "random_a", "random_b", "max_random", "max_values",
    "max_worst_case",
)
PROBLEM_SLOTS = ("no_answer", "boundary_answer", "anti_greedy")
# Used in place of skipped problem slots, so every suite has exactly 14 private cases.
FILLER_SLOTS = ("random_c", "random_d", "random_e")

MAX_ATTEMPTS = 50   # re-rolls allowed when a slot collides with an earlier input
BRUTE_COUNT = 50    # brute-force inputs per problem
BRUTE_MAX_N = 10    # default: lists/strings up to this length count as "small"


class EngineError(Exception):
    """The problem definition cannot produce a valid suite."""


def slot_rng(slug, slot, attempt=0):
    # str seeds hash with SHA-512 in CPython, so this is stable across runs and machines.
    return random.Random(f"{slug}:{slot}:{attempt}")


def check_args(problem, args):
    """Return an error message if args break a shape or problem rule, else None."""
    for (name, shape), value in zip(problem.PARAMS.items(), args, strict=True):
        if not shape.is_valid(value):
            return f"param '{name}' violates its shape: {_preview(value)}"
    if not problem.is_valid(args):
        return f"problem.is_valid rejected {_preview(args)}"
    return None


def _preview(value):
    text = repr(value)
    return text if len(text) <= 80 else text[:77] + "..."


def is_small(problem, args):
    """True if the brute-force oracle should be checked on this input."""
    limit = getattr(problem, "BRUTE_MAX_N", BRUTE_MAX_N)
    return all(len(v) <= limit for v in args if isinstance(v, (list, str)))


def _generate_args(problem, slot, rng):
    # The PRIMARY param follows the slot; the others are plain random within limits.
    return [
        shape.generate(slot if name == problem.PRIMARY else "random_a", rng)
        for name, shape in problem.PARAMS.items()
    ]


def _make_case(problem, slug, seed_slot, engine_slot, seen):
    """Generate one valid input not already in `seen`; re-roll only on duplicates."""
    for attempt in range(MAX_ATTEMPTS):
        args = _generate_args(problem, engine_slot, slot_rng(slug, seed_slot, attempt))
        error = check_args(problem, args)
        if error:
            # An invalid value is a bug in a shape or in the problem, not bad luck.
            raise EngineError(f"slot '{seed_slot}': {error}")
        key = canonical_input_key(args)
        if key not in seen:
            seen.add(key)
            return args
    raise EngineError(f"slot '{seed_slot}': no distinct input after {MAX_ATTEMPTS} attempts")


def private_inputs(problem, slug, public_inputs):
    """Return 14 (args, category) pairs, all distinct from each other and the public cases."""
    seen = {canonical_input_key(args) for args in public_inputs}
    primary = problem.PARAMS[problem.PRIMARY]
    cases = [
        (_make_case(problem, slug, slot, slot, seen), primary.category_name(slot))
        for slot in ENGINE_SLOTS
    ]
    skip = getattr(problem, "SKIP", {})
    fillers = iter(FILLER_SLOTS)
    for slot in PROBLEM_SLOTS:
        if slot not in skip:
            raise EngineError(f"'{slot}' needs special() (milestone 2) or a SKIP reason")
        filler = next(fillers)
        cases.append((_make_case(problem, slug, filler, "random_a", seen), filler))
    return cases


def brute_inputs(problem, slug, existing_inputs):
    """Return up to BRUTE_COUNT distinct small inputs not already used as cases."""
    seen = {canonical_input_key(args) for args in existing_inputs}
    out = []
    for i in range(BRUTE_COUNT * 4):  # small domains run out of fresh inputs; stop trying
        rng = slot_rng(slug, "brute", i)
        args = [shape.generate_small(rng) for shape in problem.PARAMS.values()]
        error = check_args(problem, args)
        if error:
            raise EngineError(f"brute input {i}: {error}")
        key = canonical_input_key(args)
        if key not in seen:
            seen.add(key)
            out.append(args)
            if len(out) == BRUTE_COUNT:
                break
    return out
