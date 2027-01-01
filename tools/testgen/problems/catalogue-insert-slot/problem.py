"""Index of target in a sorted distinct array, or where it would be inserted.
repair() makes about half the targets present and puts many misses right next to
existing values, where off-by-one mistakes show."""

from shapes.registry import Int, SortedDistinct

LO, HI = -10**9, 10**9
N = 10**4  # an O(n) scan is indistinguishable anyway, so no need for more
COMPARATOR = "exact"
PRIMARY = "nums"
PARAMS = {
    "nums": SortedDistinct(Int(LO, HI), length=(1, N)),
    "target": Int(LO, HI),
}
SKIP = {"no_answer": "every target has a position"}

# No wrong_too_slow.py: the naive answer is an O(n) scan, under 1 ms at n = 10**4. Reading
# the input is already O(n), so no time limit can tell O(n) from O(log n).
NO_TOO_SLOW = "an O(n) scan cannot be told apart from O(log n): reading input is O(n)"


def is_valid(args):
    return True  # the shapes already enforce sortedness, distinctness and ranges


def repair(args, rng):
    nums, target = args
    roll = rng.random()
    if roll < 0.5:
        return [nums, rng.choice(nums)]
    if roll < 0.85:
        # Just above or below an existing value: present or absent, decided by the gap.
        near = rng.choice(nums) + rng.choice([-1, 1])
        return [nums, max(LO, min(HI, near))]
    return [nums, target]


def special(category, rng):
    if category == "boundary_answer":
        # Larger than every value at full length: the answer is n, one past the end.
        nums = sorted(rng.sample(range(LO, 0), N))
        return [nums, rng.randint(1, HI)]
    if category == "anti_greedy":
        # Missing value strictly inside a gap in the middle of the array.
        n = rng.randint(1000, 5000)
        nums = sorted(rng.sample(range(-10**6, 10**6, 3), n))
        return [nums, nums[n // 2] + 1]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[2, 5, 8, 12], 8],
    [[2, 5, 8, 12], 6],
    [[-4], -9],
]
