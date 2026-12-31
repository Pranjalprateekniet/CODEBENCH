"""Is an undirected graph (adjacency lists) bipartite? The Ragged shape gives raw lists,
so repair() turns them into a valid symmetric simple graph, and in a share of inputs
keeps only edges between two random teams (always bipartite)."""

from shapes.registry import Int, Ragged

N, E = 5000, 25000  # big enough that a fresh search per player times out clearly
# Share of inputs repair() makes bipartite; tuned so the 14 answers split 7 / 7.
TEAM_SHARE = 0.5
COMPARATOR = "exact"
PRIMARY = "graph"
PARAMS = {"graph": Ragged(Int(0, N - 1), rows=(1, N), total=(0, 2 * E))}
SKIP = {"no_answer": "every graph either splits into two teams or not"}


def is_valid(args):
    (graph,) = args
    n = len(graph)
    edges = {(i, j) for i, row in enumerate(graph) for j in row}
    return (all(0 <= j < n and j != i and len(set(row)) == len(row)
                for i, row in enumerate(graph) for j in row)
            and all((j, i) in edges for i, j in edges))


def lists(n, pairs):
    graph = [[] for _ in range(n)]
    for a, b in sorted(pairs):
        graph[a].append(b)
        graph[b].append(a)
    return graph


def repair(args, rng):
    (raw,) = args
    n = len(raw)
    pairs = set()
    for i, row in enumerate(raw):
        for v in row:
            j = v % n
            if j != i and len(pairs) < E:
                pairs.add((min(i, j), max(i, j)))
    if rng.random() < TEAM_SHARE:
        team = [rng.randint(0, 1) for _ in range(n)]
        pairs = {(a, b) for a, b in pairs if team[a] != team[b]}
    return [lists(n, pairs)]


def special(category, rng):
    if category == "boundary_answer":
        # 5000 players, one connected bipartite league with many rivalries: a fresh
        # search from every player costs n * (n + edges).
        team = list(range(N))
        rng.shuffle(team)
        left, right = team[: N // 2], team[N // 2:]
        pairs = {(min(a, b), max(a, b)) for a, b in zip(left, right)}
        pairs |= {(min(a, b), max(a, b)) for a, b in zip(right, left[1:])}
        while len(pairs) < E:
            a, b = rng.choice(left), rng.choice(right)
            pairs.add((min(a, b), max(a, b)))
        return [lists(N, pairs)]
    if category == "anti_greedy":
        # A 5-cycle (no triangle) far from player 0, plus a bipartite component holding
        # player 0: checking only player 0's group, or only triangles, says yes.
        n = rng.randint(100, 500)
        pairs = {(i, i + 1) for i in range(0, n // 2 - 1)}
        ring = list(range(n - 5, n))
        pairs |= {(min(a, b), max(a, b)) for a, b in zip(ring, ring[1:] + ring[:1])}
        return [lists(n, pairs)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[[1, 3], [0, 2], [1, 3], [0, 2]]],
    [[[1, 2], [0, 2], [0, 1]]],
    [[[1], [0], [3], [2], []]],
]
