"""Moves to connect a graph: -1 if cables < n - 1, else components - 1. EdgeList gives
simple graphs (one cable per pair), which is all the problem needs."""

from shapes.registry import EdgeList

N, M = 2 * 10**4, 2 * 10**4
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
        # Exactly n - 1 cables: a random tree over 18000 offices plus 2000 spare cables
        # inside it; the other 2000 offices stand alone, so 2000 moves.
        # Relabelling a whole group on every merge costs merges * n.
        k = 18000
        order = rng.sample(range(N), N)
        pairs = set()
        for i in range(1, k):
            a, b = order[i], order[rng.randrange(i)]
            pairs.add((min(a, b), max(a, b)))
        while len(pairs) < N - 1:
            a, b = rng.sample(order[:k], 2)
            pairs.add((min(a, b), max(a, b)))
        edges = [list(p) for p in pairs]
        rng.shuffle(edges)
        return [N, edges]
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
