"""Moves to connect a graph: -1 if cables < n - 1, else components - 1. EdgeList gives
simple graphs (one cable per pair), which is all the problem needs."""

from shapes.registry import EdgeList

N, M = 10**4, 2 * 10**4
COMPARATOR = "exact"
PRIMARY = ("n", "cables")
PARAMS = {("n", "cables"): EdgeList(nodes=(1, N), edges=(0, M))}


def is_valid(args):
    return True  # the shape already enforces node labels and one cable per pair


def special(category, rng):
    if category == "no_answer":
        # One cable short of n - 1: -1 however they are placed.
        n = rng.randint(100, 3000)
        pairs = set()
        while len(pairs) < n - 2:
            a, b = rng.sample(range(n), 2)
            pairs.add((min(a, b), max(a, b)))
        return [n, [list(p) for p in pairs]]
    if category == "boundary_answer":
        # Exactly n - 1 cables, all inside one dense group, every other office alone:
        # the answer is the number of lone offices. Relabelling a whole group on every
        # merge costs n * cables.
        k = 150  # 150 offices hold C(150, 2) = 11175 >= n - 1 cables
        pairs = [[a, b] for a in range(k) for b in range(a + 1, k)][: N - 1]
        rng.shuffle(pairs)
        return [N, pairs]
    if category == "anti_greedy":
        # Plenty of cables but the network is already in one piece: 0 moves, even
        # though many cables are spare.
        n = rng.randint(100, 2000)
        order = rng.sample(range(n), n)
        pairs = {(min(a, b), max(a, b)) for a, b in zip(order, order[1:])}
        while len(pairs) < 2 * n:
            a, b = rng.sample(range(n), 2)
            pairs.add((min(a, b), max(a, b)))
        return [n, [list(p) for p in pairs]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [4, [[0, 1], [0, 2], [1, 2]]],
    [4, [[0, 1], [2, 3]]],
    [3, [[0, 1], [1, 2]]],
]
