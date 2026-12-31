"""Index of the first letter that occurs exactly once, or -1. Long random strings
have no such letter, so repair() plants one in most inputs (at varied positions)."""

from shapes.registry import LOWERCASE, Str

N = 10**5
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "s"
PARAMS = {"s": Str(LOWERCASE, length=(1, N), max_n=MAX_N)}


def is_valid(args):
    return True  # the shape already enforces length and alphabet


def plant(s, pos, rng):
    """Make s[pos] occur exactly once by rewriting its other occurrences."""
    chars = list(s)
    solo = chars[pos]
    others = [c for c in LOWERCASE if c != solo]
    for i, c in enumerate(chars):
        if c == solo and i != pos:
            chars[i] = rng.choice(others)
    return "".join(chars)


def repair(args, rng):
    (s,) = args
    if rng.random() < 0.25:
        return [s]
    # Late positions are the expensive ones for naive solutions.
    if rng.random() < 0.5:
        pos = rng.randrange(len(s))
    else:
        pos = len(s) - 1 - rng.randrange(min(len(s), 50))
    return [plant(s, pos, rng)]


def special(category, rng):
    if category == "no_answer":
        # Every letter appears at least twice.
        half = [rng.choice(LOWERCASE) for _ in range(rng.randint(500, 5000))]
        chars = half + half
        rng.shuffle(chars)
        return ["".join(chars)]
    if category == "boundary_answer":
        # Full length, and the only solo letter is the very last character.
        body = [LOWERCASE[i % 25] for i in range(N - 1)]
        rng.shuffle(body)
        return ["".join(body) + "z"]
    if category == "anti_greedy":
        # Two solo letters, the alphabetically later one first; plus repeated letters
        # whose last copies come before them (a "not seen again later" check stops there).
        filler = [rng.choice("cdefghijklm") for _ in range(rng.randint(500, 5000))]
        filler += filler
        rng.shuffle(filler)
        return ["".join(filler) + "y" + "".join(filler[:50]) + "b"]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["swiss"],
    ["noon"],
    ["abcab"],
]
