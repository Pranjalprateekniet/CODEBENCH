"""Sort an array of 0s, 1s and 2s (Dutch national flag). No guarantees."""

from shapes.registry import Array, Int

N = 10**5
MAX_N = 2 * 10**4  # input and output are both arrays; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "items"
PARAMS = {"items": Array(Int(0, 2), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every line can be sorted"}


def is_valid(args):
    return True  # the shape already enforces length and values


def special(category, rng):
    if category == "boundary_answer":
        # Fully reversed at full length: every 2 must cross every 0.
        third = N // 3
        return [[2] * third + [1] * third + [0] * (N - 2 * third)]
    if category == "anti_greedy":
        # 2s next to 0s and 1s: a one-pass partition that moves on after swapping a 2
        # to the back skips checking what it swapped in.
        return [[rng.choice([2, 2, 0, 1]) for _ in range(rng.randint(1000, 5000))]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[2, 0, 1, 2, 0]],
    [[1]],
    [[2, 2, 0]],
]
