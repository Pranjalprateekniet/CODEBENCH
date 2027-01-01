"""Cheapest src -> dst price using at most k + 1 flights (Bellman-Ford, k + 1 rounds),
or -1. The engine's raw rows are not a valid flight table, so repair() maps them onto
towns 0..n-1, drops self-loops and repeated pairs, and in most inputs adds a route
from src to dst so -1 does not dominate."""

from shapes.registry import Int, Matrix

TOWNS, PRICE = 100, 10**4
# Share of inputs that get a guaranteed route; tuned for the answer-balance gate.
ROUTE_SHARE = 0.6
COMPARATOR = "exact"
PRIMARY = "flights"
PARAMS = {
    "n": Int(2, TOWNS),
    "flights": Matrix(Int(0, PRICE), rows=(0, TOWNS * (TOWNS - 1) // 2), cols=(3, 3)),
    "src": Int(0, TOWNS - 1),
    "dst": Int(0, TOWNS - 1),
    "k": Int(0, TOWNS - 1),
}


def is_valid(args):
    n, flights, src, dst, k = args
    pairs = {(a, b) for a, b, _ in flights}
    ok_flights = all(0 <= a < n and 0 <= b < n and a != b and 1 <= p <= PRICE
                     for a, b, p in flights)
    return (ok_flights and len(pairs) == len(flights) <= n * (n - 1) // 2
            and src != dst and max(src, dst, k) < n)


def table(n, rows):
    """Rows mapped onto towns 0..n-1, no self-loops, one flight per ordered pair."""
    seen, out = set(), []
    for a, b, p in rows:
        a, b = a % n, b % n
        if a != b and (a, b) not in seen and len(out) < n * (n - 1) // 2:
            seen.add((a, b))
            out.append([a, b, 1 + p % PRICE])
    return out


def add_route(n, flights, src, dst, hops, rng):
    """Add (or reprice) flights along a random route of `hops` flights src -> dst."""
    middle = rng.sample([t for t in range(n) if t not in (src, dst)], min(hops - 1, n - 2))
    path = [src] + middle + [dst]
    by_pair = {(a, b): i for i, (a, b, _) in enumerate(flights)}
    for a, b in zip(path, path[1:]):
        if (a, b) in by_pair:
            flights[by_pair[(a, b)]][2] = rng.randint(1, PRICE)
        elif len(flights) < n * (n - 1) // 2:
            flights.append([a, b, rng.randint(1, PRICE)])
    return flights


def repair(args, rng):
    n, rows, src, dst, k = args
    flights = table(n, rows)
    src, dst = src % n, dst % n
    if src == dst:
        dst = (src + 1) % n
    k %= n
    if rng.random() < ROUTE_SHARE:
        flights = add_route(n, flights, src, dst, rng.randint(1, k + 1), rng)
    return [n, flights, src, dst, k]


def special(category, rng):
    if category == "no_answer":
        # dst is reachable, but only through more flights than allowed: -1.
        n = rng.randint(10, 50)
        path = rng.sample(range(n), n)
        flights = [[a, b, rng.randint(1, PRICE)] for a, b in zip(path, path[1:])]
        return [n, flights, path[0], path[-1], rng.randint(0, n - 3)]
    if category == "boundary_answer":
        # 100 towns, the full 4950 flights (every pair a < b), k = 99: trying every
        # route explodes, while k + 1 rounds of relaxation stay small.
        flights = [[a, b, rng.randint(1, PRICE)] for a in range(TOWNS) for b in range(a + 1, TOWNS)]
        rng.shuffle(flights)
        return [TOWNS, flights, 0, TOWNS - 1, TOWNS - 1]
    if category == "anti_greedy":
        # A cheap long route and a dearer short one: ignoring the limit picks the long
        # one; relaxing in place lets one round use several flights.
        n = rng.randint(20, 60)
        k = rng.randint(1, 5)
        hops = list(range(1, k + 3))
        flights = [[0, hops[0], 1]] + [[a, b, 1] for a, b in zip(hops, hops[1:])]
        flights.append([hops[-1], n - 1, 1])
        flights.append([0, n - 1, PRICE])
        return [n, flights, 0, n - 1, k]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [4, [[0, 1, 100], [1, 2, 50], [2, 3, 50], [1, 3, 200]], 0, 3, 1],
    [3, [[0, 1, 5], [1, 2, 5], [0, 2, 20]], 0, 2, 0],
    [3, [[1, 0, 7]], 0, 2, 2],
]
