"""Levenshtein distance between two lowercase strings. No guarantees beyond the shapes.

The O(m * n) Python reference must finish all 17 cases inside the validator's
2.5 s, so mid-size slots use length 100; full 500 x 500 appears in special()."""

from shapes.registry import LOWERCASE, Str

COMPARATOR = "exact"
PRIMARY = "source"
PARAMS = {
    "source": Str(LOWERCASE, length=(0, 500), medium=100),
    "target": Str(LOWERCASE, length=(0, 500), medium=100),
}
SKIP = {"no_answer": "any two strings have a distance"}


def is_valid(args):
    return True  # the shapes already enforce length and alphabet


def special(category, rng):
    if category == "boundary_answer":
        # Both at full length over disjoint letters: the answer is exactly 500.
        source = "".join(rng.choice(LOWERCASE[:13]) for _ in range(500))
        target = "".join(rng.choice(LOWERCASE[13:]) for _ in range(500))
        return [source, target]
    if category == "anti_greedy":
        # One deletion at the front shifts every position: position-by-position
        # comparison sees ~all mismatches, the real distance is 1.
        source = "".join(rng.choice(LOWERCASE) for _ in range(rng.randint(100, 400)))
        return [source, source[1:]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["plan", "play"],
    ["kitten", "sitting"],
    ["", ""],
]
