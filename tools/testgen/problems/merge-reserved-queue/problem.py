"""Merge sorted first[:m] with sorted second (first ends in n placeholder zeros).
repair() sorts both lists, sets m and n, and lays out the placeholders, so the
engine's value patterns survive but every input meets the guarantees."""

from shapes.registry import Array, Int

M, V = 25000, 10**5
MAX_N = 3000  # input and output are both arrays; anti_greedy still uses m = n = 25000
COMPARATOR = "exact"
PRIMARY = "first"
PARAMS = {
    "first": Array(Int(-V, V), length=(0, 2 * M), max_n=MAX_N),
    "m": Int(0, M),
    "second": Array(Int(-V, V), length=(0, M)),
    "n": Int(0, M),
}
SKIP = {"no_answer": "every pair of lists merges"}


def is_valid(args):
    first, m, second, n = args
    return (
        m + n >= 1 and len(first) == m + n and len(second) == n
        and all(a <= b for a, b in zip(first[:m], first[1:m]))
        and all(a <= b for a, b in zip(second, second[1:]))
        and all(v == 0 for v in first[m:])
    )


def is_small(args):
    # first carries m + n entries, so a small case may pass the default length of 10.
    return args[1] + args[3] <= 20


def layout(real, second):
    real, second = sorted(real), sorted(second)
    return [real + [0] * len(second), len(real), second, len(second)]


def repair(args, rng):
    first, _, second, _ = args
    if not first and not second:
        second = [rng.randint(-V, V)]
    return layout(first[:M], second)


def special(category, rng):
    if category == "boundary_answer":
        # first holds no real tickets at all, only placeholders.
        return layout([], [rng.randint(-V, V) for _ in range(M // 5)])
    if category == "anti_greedy":
        # Full size, and every ticket in second is smaller than every real ticket in
        # first: merging from the front overwrites first's tickets before they are read,
        # and inserting one by one shifts all of first each time (m * n steps).
        k = M
        return layout([rng.randint(1, V) for _ in range(k)], [rng.randint(-V, 0) for _ in range(k)])
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 4, 7, 0, 0], 3, [2, 5], 2],
    [[0], 0, [3], 1],
    [[-3, 5, 0, 0, 0], 2, [-4, 0, 9], 3],
]
