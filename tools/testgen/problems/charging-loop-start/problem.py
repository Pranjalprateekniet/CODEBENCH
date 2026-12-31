"""Gas-station start index, or -1, with at most one valid start (the comparator needs
a unique answer). valid_starts() counts the starts in O(n); repair() balances most
loops to a total of exactly 0 (one start is then typical) and drains any loop with
several starts to -1."""

from shapes.registry import Array, Int

N, V = 10**5, 10**4
MAX_N = 5000  # keeps the bundle small; max_worst_case and specials still use 10**5
# Share of inputs repair() balances to total 0 (usually solvable); the rest drain to -1.
SOLVABLE_SHARE = 0.6
COMPARATOR = "exact"
PRIMARY = "charge"
PARAMS = {
    "charge": Array(Int(0, V), length=(1, N), max_n=MAX_N),
    "drain": Array(Int(0, V), length=(1, N), max_n=MAX_N),
}


def valid_starts(charge, drain):
    """Starts i whose running balance never drops below 0 over one loop."""
    n = len(charge)
    pre = [0] * (n + 1)  # pre[j] = sum of (charge - drain) over stops 0..j-1
    for i in range(n):
        pre[i + 1] = pre[i] + charge[i] - drain[i]
    total = pre[n]
    if total < 0:
        return []
    suffix_min = [0] * (n + 1)  # min of pre[j] for j in i+1..n
    suffix_min[n] = pre[n]
    for j in range(n - 1, -1, -1):
        suffix_min[j] = min(pre[j + 1], suffix_min[j + 1])
    out, prefix_min = [], pre[0]
    for i in range(n):
        prefix_min = min(prefix_min, pre[i])  # min of pre[0..i]
        if pre[i] <= suffix_min[i] and pre[i] <= total + prefix_min:
            out.append(i)
    return out


def is_valid(args):
    charge, drain = args
    return len(charge) == len(drain) and len(valid_starts(charge, drain)) <= 1


def balanced(charge, drain, rng):
    """Same stops, total balance exactly 0 (drain adjusted), so starts are rare."""
    drain = list(drain)
    gap = sum(charge) - sum(drain)
    order = list(range(len(drain)))
    rng.shuffle(order)
    for i in order:
        if gap == 0:
            break
        step = max(-drain[i], min(V - drain[i], gap))
        drain[i] += step
        gap -= step
    return drain


def drained(charge, drain):
    """Raise drains (then lower charges) until the loop's total balance is -1: no start."""
    charge, drain = list(charge), list(drain)
    gap = sum(charge) - sum(drain) + 1
    for i in range(len(drain)):
        step = min(V - drain[i], gap)
        drain[i] += step
        gap -= step
    for i in range(len(charge)):
        step = min(charge[i], gap)
        charge[i] -= step
        gap -= step
    return charge, drain


def repair(args, rng):
    charge, drain = args
    n = min(len(charge), len(drain))
    charge, drain = charge[:n], drain[:n]
    if rng.random() < SOLVABLE_SHARE:
        drain = balanced(charge, drain, rng)
    if len(valid_starts(charge, drain)) > 1:
        charge, drain = drained(charge, drain)
    return [charge, drain]


def special(category, rng):
    if category == "no_answer":
        charge = [rng.randint(0, V) for _ in range(rng.randint(100, 5000))]
        return [charge, [min(V, c + rng.randint(1, 5)) for c in charge]]
    if category == "boundary_answer":
        # Full length, the only start is the last stop, and every earlier start runs
        # most of the way round before failing: trying each start costs n^2.
        half = N // 2
        gains = [rng.randint(1, V) for _ in range(half)]
        net = gains + [-g for g in rng.sample(gains, half)]
        net = net[1:] + net[:1]  # the rising half now starts at stop n - 1
        return [[max(0, d) for d in net], [max(0, -d) for d in net]]
    if category == "anti_greedy":
        # The stop with the most spare charge is not the answer.
        n = rng.randint(1000, 5000)
        net = [rng.randint(1, 50) for _ in range(n // 2)]
        net = net + [-x for x in net]
        k = rng.randrange(n // 2, n)
        net[k] += 500
        net[(k + 1) % n] -= 500
        charge = [max(0, d) + 100 for d in net]
        drain = [max(0, -d) + 100 for d in net]
        if len(valid_starts(charge, drain)) > 1:
            charge, drain = drained(charge, drain)
        return [charge, drain]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[3, 1, 4, 2], [2, 3, 1, 4]],
    [[1, 1], [2, 2]],
    [[0, 5, 0], [2, 1, 2]],
]
