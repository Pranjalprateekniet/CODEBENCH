"""[first, last] index of target in a sorted array with repeats, or [-1, -1].
repair() sorts the array, adds runs of repeated labels, and picks present targets
most of the time."""

from shapes.registry import Array, Int

N, V = 10**4, 10**9  # an O(n) scan is indistinguishable anyway, so no need for more
COMPARATOR = "exact"
PRIMARY = "labels"
PARAMS = {"labels": Array(Int(-V, V), length=(0, N)), "target": Int(-V, V)}
NO_TOO_SLOW = "an O(n) scan cannot be told apart from O(log n): reading input is O(n)"


def is_valid(args):
    labels, _ = args
    return all(a <= b for a, b in zip(labels, labels[1:]))


def repair(args, rng):
    labels, target = args
    out = sorted(labels)
    if len(out) > 2 and rng.random() < 0.6:
        # Copy one label over a run of neighbours so repeats are common.
        i = rng.randrange(len(out))
        j = min(len(out), i + rng.randint(2, max(2, len(out) // 4)))
        out[i:j] = [out[i]] * (j - i)
    if out and rng.random() < 0.65:
        target = rng.choice(out)
    elif out and rng.random() < 0.5:
        target = max(-V, min(V, rng.choice(out) + rng.choice([-1, 1])))
    return [out, target]


def special(category, rng):
    if category == "no_answer":
        labels = sorted(rng.randint(0, V) for _ in range(rng.randint(100, 5000)))
        return [labels, -1]  # below every label
    if category == "boundary_answer":
        # Every box has the target label: the span is the whole shelf.
        t = rng.randint(-V, V)
        return [[t] * N, t]
    if category == "anti_greedy":
        # A long run of the target in the middle: the first and last copies are far
        # from wherever a plain binary search first lands.
        t = rng.randint(-10**6, 10**6)
        left = sorted(rng.randint(-V, t - 1) for _ in range(rng.randint(10, 2000)))
        right = sorted(rng.randint(t + 1, V) for _ in range(rng.randint(10, 2000)))
        return [left + [t] * rng.randint(2, 3000) + right, t]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[2, 4, 4, 4, 7], 4],
    [[2, 4, 4, 4, 7], 5],
    [[6], 6],
]
