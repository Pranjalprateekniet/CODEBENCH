"""Does the decimal form of x read the same reversed (negatives never do)? Random ints
are almost never palindromes, so repair() mirrors many of them (and turns some
negatives, which are always false, into mirrored positives)."""

from shapes.registry import Int

LO, HI = -2**31, 2**31 - 1
COMPARATOR = "exact"
PRIMARY = "x"
PARAMS = {"x": Int(LO, HI, small=(-1000, 10**5))}
# Shares of inputs repair() mirrors; chosen so the 14 answers split 7 true / 7 false.
MIRROR_SHARE, NEGATIVE_SHARE = 0.5, 0.25
SKIP = {"no_answer": "every reading is either a mirror or not"}
NO_TOO_SLOW = "x has at most 10 digits, so every correct solution is instant"


def is_valid(args):
    return True  # the shape already enforces the int range


def mirror(x):
    """x with its second half replaced by the reverse of its first half (<= HI)."""
    digits = str(x)
    half = digits[: (len(digits) + 1) // 2]
    value = int(half + half[: len(digits) // 2][::-1])
    return value if value <= HI else 2147447412  # the largest palindrome that fits


def near_miss(x, rng):
    """A mirror of x with one inner digit changed (never the centre one), so the
    outer digits still match but the reading is no longer a mirror."""
    digits = list(str(mirror(x)))
    n = len(digits)
    i = rng.choice([k for k in range(1, n - 1) if 2 * k != n - 1])
    digits[i] = rng.choice([d for d in "0123456789" if d != digits[i]])
    value = int("".join(digits))
    return value if value <= HI else int("".join(digits[1:]))


def repair(args, rng):
    (x,) = args
    if x >= 0 and rng.random() < MIRROR_SHARE:
        return [mirror(x)]
    if x >= 1000 and rng.random() < 0.5:
        return [near_miss(x, rng)]
    if x < -1 and x != LO and rng.random() < NEGATIVE_SHARE:
        # Half the int range is negative (always false); mirror some of it instead.
        return [mirror(-(x + 1))]
    return [x]


def special(category, rng):
    if category == "boundary_answer":
        # A 10-digit mirror near the top of the range (the max slots already give
        # 2147447412, the largest one): reversing the whole number overflows int.
        return [mirror(rng.randint(2 * 10**9, HI))]
    if category == "anti_greedy":
        # A mirrored number with a 0 appended: the usual half-reversal loop accepts it
        # unless trailing zeros are handled.
        return [mirror(rng.randint(1, 99999)) * 10]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [1331],
    [-7],
    [120],
]
