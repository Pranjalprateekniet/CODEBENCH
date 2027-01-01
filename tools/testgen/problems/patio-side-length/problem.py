"""floor(sqrt(x)) for 0 <= x < 2**31. No guarantees beyond the shape."""

from shapes.registry import Int

HI = 2**31 - 1
COMPARATOR = "exact"
PRIMARY = "x"
PARAMS = {"x": Int(0, HI, small=(0, 10**4))}
SKIP = {"no_answer": "every x has a largest patio (0 tiles gives side 0)"}
NO_TOO_SLOW = "even a linear scan stops after sqrt(2**31) ~ 46341 steps, well under 2.5 s"


def is_valid(args):
    return True  # the shape already enforces the range


def special(category, rng):
    if category == "boundary_answer":
        # One tile short of the largest perfect square that fits in int: 46340^2 - 1.
        # mid * mid overflows int in Java/C++ binary searches near here.
        return [46340 * 46340 - 1]
    if category == "anti_greedy":
        # k^2 + k + 1: its square root is just above k + 0.5, so rounding gives k + 1.
        k = rng.randint(10**3, 46339)
        return [k * k + k + 1]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [17],
    [0],
    [81],
]
