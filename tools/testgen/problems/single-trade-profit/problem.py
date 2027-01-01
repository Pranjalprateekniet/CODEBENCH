"""Best profit from one buy followed by a later sell (0 if none). No guarantees."""

from shapes.registry import Array, Int

N, HI = 10**5, 10**5
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "prices"
PARAMS = {"prices": Array(Int(0, HI), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "0 (no profitable trade) is an ordinary answer, covered by sorted_desc"}


def is_valid(args):
    return True  # the shape already enforces length and range


def special(category, rng):
    if category == "boundary_answer":
        # The best trade uses the very first and very last day of a long run.
        prices = [rng.randint(1, HI - 1) for _ in range(MAX_N)]
        prices[0], prices[-1] = 0, HI
        return [prices]
    if category == "anti_greedy":
        # The highest price comes first and the lowest last, so max - min is not a
        # trade; the real answer is a smaller rise in the middle.
        n = rng.randint(1000, 5000)
        middle = [rng.randint(HI // 4, 3 * HI // 4) for _ in range(n)]
        return [[HI] + middle + [0]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[6, 2, 9, 4, 1, 5]],
    [[9, 7, 4, 2]],
    [[3, 3, 8]],
]
