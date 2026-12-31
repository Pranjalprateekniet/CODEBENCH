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
# Used in place of skipped problem slots, and of engine slots whose only possible
# inputs are already taken (e.g. a minimum that is also a public case), so every
# suite has exactly 14 private cases.
FILLER_SLOTS = ("random_c", "random_d", "random_e", "random_f", "random_g", "random_h")

MAX_ATTEMPTS = 50   # re-rolls allowed when a slot collides with an earlier input
BRUTE_COUNT = 50    # brute-force inputs per problem
BRUTE_MAX_N = 10    # default: lists/strings up to this length count as "small"


class EngineError(Exception):
    """The problem definition cannot produce a valid suite."""


def slot_rng(slug, slot, attempt=0):
    # str seeds hash with SHA-512 in CPython, so this is stable across runs and machines.
    return random.Random(f"{slug}:{slot}:{attempt}")


def param_names(problem):
    """Signature-order parameter names. A shape may span several adjacent params
    (a tuple key such as ("numCourses", "prerequisites")) when their values depend
    on each other."""
    names = []
    for key in problem.PARAMS:
        names.extend(key if isinstance(key, tuple) else [key])
    return names


def _split(problem, args):
    """Yield (key, shape, value) per PARAMS entry; a tuple key gets a list of values."""
    i = 0
    for key, shape in problem.PARAMS.items():
        width = len(key) if isinstance(key, tuple) else 1
        yield key, shape, (list(args[i:i + width]) if width > 1 else args[i])
        i += width


def _join(problem, values):
    """Inverse of _split: flatten one value per PARAMS entry into the argument list."""
    args = []
    for key, value in zip(problem.PARAMS, values, strict=True):
        if isinstance(key, tuple):
            args.extend(value)
        else:
            args.append(value)
    return args


def check_args(problem, args):
    """Return an error message if args break a shape or problem rule, else None."""
    if len(args) != len(param_names(problem)):
        return f"expected {len(param_names(problem))} args, got {len(args)}"
    for key, shape, value in _split(problem, args):
        if not shape.is_valid(value):
            return f"param {key!r} violates its shape: {_preview(value)}"
    if not problem.is_valid(args):
        return f"problem.is_valid rejected {_preview(args)}"
    return None


def _preview(value):
    text = repr(value)
    return text if len(text) <= 80 else text[:77] + "..."


def is_small(problem, args):
    """True if the brute-force oracle should be checked on this input."""
    if hasattr(problem, "is_small"):  # e.g. brute force that recurses on an int value
        return problem.is_small(args)
    limit = getattr(problem, "BRUTE_MAX_N", BRUTE_MAX_N)
    return all(len(v) <= limit for v in args if isinstance(v, (list, str)))


def _repaired(problem, args, rng):
    # repair() makes generated args satisfy the problem's guarantee (e.g. one answer).
    return problem.repair(args, rng) if hasattr(problem, "repair") else args


def _secondary_slot(slot):
    # The other params are plain random within limits, except in small_nontrivial:
    # a small case must be small in every param so the brute-force oracle can check it.
    return slot if slot == "small_nontrivial" else "random_a"


def _engine_args(problem, slot, rng):
    values = [
        shape.generate(slot if key == problem.PRIMARY else _secondary_slot(slot), rng)
        for key, shape in problem.PARAMS.items()
    ]
    return _repaired(problem, _join(problem, values), rng)


def check_generated(problem, args):
    """check_args plus is_fair(): generated inputs must have one gradable answer.

    is_fair is optional. A problem whose comparator cannot accept every correct
    answer (e.g. `exact` on a topological order) uses it to keep generated inputs
    to those with a single correct answer. Hand-picked PUBLIC cases are exempt.
    """
    error = check_args(problem, args)
    if error is None and hasattr(problem, "is_fair") and not problem.is_fair(args):
        error = f"problem.is_fair rejected {_preview(args)}"
    return error


def _make_case(problem, slug, seed_slot, produce, seen):
    """Call produce(rng) until it gives an input not in `seen`; re-roll only on duplicates.
    Returns None if every attempt was a duplicate."""
    for attempt in range(MAX_ATTEMPTS):
        args = produce(slot_rng(slug, seed_slot, attempt))
        error = check_generated(problem, args)
        if error:
            # An invalid value is a bug in a shape or in the problem, not bad luck.
            raise EngineError(f"slot '{seed_slot}': {error}")
        key = canonical_input_key(args)
        if key not in seen:
            seen.add(key)
            return args
    return None


def _engine_case(problem, slug, seed_slot, slot, seen):
    return _make_case(problem, slug, seed_slot, lambda rng: _engine_args(problem, slot, rng), seen)


def _filler_case(problem, slug, fillers, seen):
    """A random case under the next filler name, for a slot that could not be filled."""
    filler = next(fillers, None)
    if filler is None:
        raise EngineError("ran out of filler slots")
    args = _engine_case(problem, slug, filler, "random_a", seen)
    if args is None:
        raise EngineError(f"filler '{filler}': no distinct input after {MAX_ATTEMPTS} attempts")
    return args, filler


def private_inputs(problem, slug, public_inputs):
    """Return 14 (args, category) pairs, all distinct from each other and the public cases."""
    seen = {canonical_input_key(args) for args in public_inputs}
    primary = problem.PARAMS[problem.PRIMARY]
    skip = getattr(problem, "SKIP", {})
    fillers = iter(FILLER_SLOTS)
    cases = []
    for slot in ENGINE_SLOTS:
        args = _engine_case(problem, slug, slot, slot, seen)
        cases.append((args, primary.category_name(slot)) if args is not None
                     else _filler_case(problem, slug, fillers, seen))
    for slot in PROBLEM_SLOTS:
        if slot in skip:
            cases.append(_filler_case(problem, slug, fillers, seen))
        elif hasattr(problem, "special"):
            # special() builds the whole input itself; repair() is not applied to it.
            produce = lambda rng, slot=slot: problem.special(slot, rng)  # noqa: E731
            args = _make_case(problem, slug, slot, produce, seen)
            if args is None:
                raise EngineError(f"special '{slot}': no distinct input after {MAX_ATTEMPTS} tries")
            cases.append((args, slot))
        else:
            raise EngineError(f"'{slot}' needs special() or a SKIP reason")
    return cases


def brute_inputs(problem, slug, existing_inputs):
    """Return up to BRUTE_COUNT distinct small inputs not already used as cases."""
    seen = {canonical_input_key(args) for args in existing_inputs}
    out = []
    for i in range(BRUTE_COUNT * 4):  # small domains run out of fresh inputs; stop trying
        rng = slot_rng(slug, "brute", i)
        values = [shape.generate_small(rng) for shape in problem.PARAMS.values()]
        args = _repaired(problem, _join(problem, values), rng)
        error = check_generated(problem, args)
        if error:
            raise EngineError(f"brute input {i}: {error}")
        key = canonical_input_key(args)
        if key not in seen:
            seen.add(key)
            out.append(args)
            if len(out) == BRUTE_COUNT:
                break
    return out
