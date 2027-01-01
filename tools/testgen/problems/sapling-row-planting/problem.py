"""Can n saplings be added to a 0/1 row with no two 1s adjacent? repair() removes
adjacent 1s (the guarantee) and picks n around the row's true capacity, so about half
the answers are true."""

from shapes.registry import Array, Int

N = 5 * 10**4
MAX_N = 5000  # keeps the bundle small; max_worst_case and specials still use 5 * 10**4
# Share of inputs whose n fits; chosen so the 14 answers split 7 true / 7 false.
TRUE_SHARE = 0.55
COMPARATOR = "exact"
PRIMARY = "plots"
PARAMS = {"plots": Array(Int(0, 1), length=(1, N), max_n=MAX_N), "n": Int(0, N)}
SKIP = {"no_answer": "every request is either possible or not"}


def capacity(plots):
    """Most saplings that fit: plant greedily left to right wherever allowed."""
    row, count = list(plots), 0
    for i in range(len(row)):
        if row[i] == 0 and (i == 0 or row[i - 1] == 0) and (i == len(row) - 1 or row[i + 1] == 0):
            row[i] = 1
            count += 1
    return count


def is_valid(args):
    plots, n = args
    return n <= len(plots) and all(not (a and b) for a, b in zip(plots, plots[1:]))


def spaced(plots):
    out = list(plots)
    for i in range(1, len(out)):
        if out[i] and out[i - 1]:
            out[i] = 0
    return out


def repair(args, rng):
    plots = spaced(args[0])
    cap = capacity(plots)
    if rng.random() < TRUE_SHARE or cap == len(plots):
        n = cap if rng.random() < 0.6 else rng.randint(0, cap)
    else:  # n above capacity: just one too many, or any larger request
        n = cap + 1 if rng.random() < 0.6 else rng.randint(cap + 1, len(plots))
    return [plots, n]


def special(category, rng):
    if category == "boundary_answer":
        # A full-length empty row asking for one more than its capacity (N / 2): one
        # placement at a time with a rescan from the start costs n * capacity steps.
        return [[0] * N, N // 2 + 1]
    if category == "anti_greedy":
        # Long empty runs touching both ends of the row, n equal to the exact capacity:
        # treating the ends as walls undercounts, not marking new saplings overcounts.
        plots = [0] * rng.randint(2, 9)
        for _ in range(rng.randint(100, 500)):
            plots += [1] + [0] * rng.randint(1, 9)
        plots += [0] * rng.randint(2, 9)
        return [plots, capacity(plots)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 0, 0, 0, 0, 1], 1],
    [[0, 0, 1, 0, 0], 3],
    [[0], 1],
]
