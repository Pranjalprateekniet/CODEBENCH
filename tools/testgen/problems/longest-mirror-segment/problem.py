"""Leftmost longest palindromic substring. repair() plants a palindrome in some inputs
so answers are not all one or two letters long."""

from shapes.registry import LOWERCASE, Str

N = 1000
COMPARATOR = "exact"
PRIMARY = "s"
# Mid-size slots use length 100 so the O(n^2) reference stays well inside 2.5 s.
PARAMS = {"s": Str(LOWERCASE, length=(1, N), medium=100)}
SKIP = {"no_answer": "every string has a palindromic substring (any single letter)"}


def is_valid(args):
    return True  # the shape already enforces length and alphabet


def repair(args, rng):
    (s,) = args
    if len(s) < 4 or rng.random() < 0.4:
        return [s]
    # Overwrite a random stretch with a palindrome (odd or even length).
    k = rng.randint(2, max(2, len(s) // 3))
    half = [rng.choice(LOWERCASE) for _ in range((k + 1) // 2)]
    pal = half + half[: k // 2][::-1]
    i = rng.randint(0, len(s) - k)
    return [s[:i] + "".join(pal) + s[i + k:]]


def special(category, rng):
    if category == "boundary_answer":
        # The whole full-length string is a palindrome: all "a" around one other letter,
        # so every substring check runs long (cubic checking times out).
        mid = rng.choice(LOWERCASE[1:])
        return ["a" * (N // 2) + mid + "a" * (N // 2 - 1)]
    if category == "anti_greedy":
        # A block and its reverse far apart: the string and its reverse share a long
        # substring that is not a palindrome. The true answer is a short one, and two
        # answers tie in length (the earlier one wins).
        block = "".join(rng.sample(LOWERCASE[:20], 12))
        middle = "".join(rng.choice("uvwxyz") for _ in range(rng.randint(50, 200)))
        return [block + "qq" + middle + "rr" + block[::-1]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["racecars"],
    ["abcd"],
    ["xaabbz"],
]
