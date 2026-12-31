"""Indices of the two values summing to target. Exactly one valid pair is guaranteed,
so repair() plants a pair and moves any other value that would form a second one."""

from collections import Counter
from itertools import count

from shapes.registry import Array, Int

LO, HI = -10**9, 10**9
MAX_N = 2 * 10**4  # keeps the bundle < 2 MB; max_worst_case still uses n = 10**5
COMPARATOR = "unordered"
PRIMARY = "nums"
PARAMS = {
    "nums": Array(Int(LO, HI), length=(2, 10**5), max_n=MAX_N),
    "target": Int(LO, HI),
}
SKIP = {"no_answer": "exactly one valid pair is guaranteed"}


def count_pairs(nums, target):
    """Number of index pairs i < j with nums[i] + nums[j] == target, in O(n)."""
    counts, pairs = Counter(nums), 0
    for value, c in counts.items():
        other = target - value
        if value < other:
            pairs += c * counts.get(other, 0)
        elif value == other:
            pairs += c * (c - 1) // 2
    return pairs


def is_valid(args):
    nums, target = args
    return count_pairs(nums, target) == 1


def _free_value(value, banned, placed, target):
    """The value nearest to `value` that is not a pair value and pairs with nothing placed."""
    for step in count():
        for cand in (value + step, value - step):
            if LO <= cand <= HI and cand not in banned and target - cand not in placed:
                return cand
    raise AssertionError("unreachable")


def plant_pair(nums, i, j, target, rng):
    """Make (i, j) the only pair summing to target, changing as few values as possible."""
    nums = list(nums)
    a = nums[i]
    if not LO <= target - a <= HI:
        a = rng.randint(max(LO, target - HI), min(HI, target - LO))
    nums[i], nums[j] = a, target - a
    # Another index forms a pair with i or j only by holding one of the pair's values.
    banned, placed = {a, target - a}, set()
    for k, value in enumerate(nums):
        if k not in (i, j):
            nums[k] = _free_value(value, banned, placed, target)
            placed.add(nums[k])
    return nums


def repair(args, rng):
    nums, target = args
    n = len(nums)
    i, j = sorted(rng.sample(range(n), 2))
    if rng.random() < 0.3:  # pair ending at the last index catches loops that stop early
        i, j = rng.randrange(n - 1), n - 1
    if LO <= nums[i] + nums[j] <= HI:
        target = nums[i] + nums[j]  # keeps the slot's pattern (e.g. all_equal) intact
    return [plant_pair(nums, i, j, target, rng), target]


def special(category, rng):
    if category == "boundary_answer":
        # Largest n, extreme values, pair at the two ends: overflow-prone and found last.
        nums = PARAMS["nums"].generate("max_random", rng)
        nums[0] = HI
        return [plant_pair(nums, 0, len(nums) - 1, 0, rng), 0]
    if category == "anti_greedy":
        # target/2 appears once, first: reusing one index (x + x) looks like an answer.
        target = 2 * rng.randint(-10**8, 10**8)
        nums = PARAMS["nums"].generate("random_a", rng) + [0, 0]
        nums[0] = target // 2
        i, j = sorted(rng.sample(range(1, len(nums)), 2))
        return [plant_pair(nums, i, j, target, rng), target]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[2, 7, 11, 15], 9],
    [[3, 2, 4], 6],
    [[3, 3], 6],
]
