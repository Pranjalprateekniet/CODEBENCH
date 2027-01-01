"""Number of contiguous subarrays summing to k (prefix sums + counts). The count is at
most n(n+1)/2 ~ 2 * 10**8 at n = 2 * 10**4, inside int. A random k almost never
matches, so repair() takes k from the sum of a random subarray in most inputs."""

from shapes.registry import Array, Int

N, V, K = 2 * 10**4, 1000, 10**7
COMPARATOR = "exact"
PRIMARY = "changes"
PARAMS = {"changes": Array(Int(-V, V), length=(1, N)), "k": Int(-K, K)}


def is_valid(args):
    return True  # the shapes already enforce the ranges


def repair(args, rng):
    changes, k = args
    if rng.random() < 0.8:
        i = rng.randrange(len(changes))
        j = rng.randint(i + 1, min(len(changes), i + rng.choice([1, 5, 50, 1000])))
        k = sum(changes[i:j])
    return [changes, k]


def special(category, rng):
    if category == "no_answer":
        # k beyond any run's total: the answer is 0.
        changes = [rng.randint(-V, V) for _ in range(rng.randint(1000, 5000))]
        return [changes, sum(abs(c) for c in changes) + 1]
    if category == "boundary_answer":
        # All zeros at full length, k = 0: every one of n(n+1)/2 runs counts.
        return [[0] * N, 0]
    if category == "anti_greedy":
        # Negative values: a sliding window that only grows on "too small" and shrinks
        # on "too big" misses runs.
        changes = [rng.choice([-3, -2, -1, 1, 2, 3]) for _ in range(rng.randint(1000, 5000))]
        return [changes, rng.choice([0, 1, -1, 2])]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[2, -1, 1, 2], 2],
    [[5], 3],
    [[0, 0], 0],
]
