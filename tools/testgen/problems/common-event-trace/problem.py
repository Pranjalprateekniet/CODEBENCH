"""Length of the longest common subsequence of two lowercase strings. No guarantees
beyond the shapes.

The O(m * n) Python reference must finish all 17 cases inside the validator's
2.5 s, so mid-size slots use length 100. Max slots grow only `first` (the other
param stays random); boundary_answer is the full 500 x 500 case."""

from shapes.registry import LOWERCASE, Str

N = 500
COMPARATOR = "exact"
PRIMARY = "first"
PARAMS = {
    "first": Str(LOWERCASE, length=(1, N), medium=100),
    "second": Str(LOWERCASE, length=(1, N), medium=100),
}


def is_valid(args):
    return True  # the shapes already enforce length and alphabet


def letters(alphabet, n, rng):
    return "".join(rng.choice(alphabet) for _ in range(n))


def special(category, rng):
    if category == "no_answer":
        # Disjoint alphabets: nothing in common, the answer is 0.
        return [letters(LOWERCASE[:13], rng.randint(50, N), rng),
                letters(LOWERCASE[13:], rng.randint(50, N), rng)]
    if category == "boundary_answer":
        # Identical full-length logs: the answer is the whole length, 500.
        same = letters(LOWERCASE, N, rng)
        return [same, same]
    if category == "anti_greedy":
        # second starts with a letter found only at first's end: greedily matching it
        # skips all of first, but the best trace ignores that letter.
        body = letters(LOWERCASE[:25], rng.randint(100, 400), rng)
        return [body + "z", "z" + body]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["growth", "throw"],
    ["aaaa", "aa"],
    ["xyz", "abc"],
]
