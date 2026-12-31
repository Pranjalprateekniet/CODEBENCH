"""Lexicographically smallest topological order of courses, or [] on a cycle.

The answer is unique by definition (smallest available label first), so the
`exact` comparator is fair on any DAG. EdgeList builds general branching DAGs;
special() adds cycles and the case where "any valid order" is not enough.
"""

import heapq
from collections import deque

from shapes.registry import EdgeList

COMPARATOR = "exact"
GRAPH = EdgeList(nodes=(1, 5000), edges=(0, 10**4), order="to_from")
PRIMARY = ("numCourses", "prerequisites")
PARAMS = {PRIMARY: GRAPH}


def _adjacency(n, edges):
    after, indeg = [[] for _ in range(n)], [0] * n
    for course, prereq in edges:
        after[prereq].append(course)
        indeg[course] += 1
    return after, indeg


def topo_order(n, edges, smallest_first=True):
    """Kahn's algorithm with a min-heap (the answer) or a FIFO queue (a valid order
    that is usually not the smallest). None if there is a cycle."""
    after, indeg = _adjacency(n, edges)
    heap = [v for v in range(n) if indeg[v] == 0]  # ascending, so already a heap
    fifo = deque(heap)
    order = []
    while heap if smallest_first else fifo:
        u = heapq.heappop(heap) if smallest_first else fifo.popleft()
        order.append(u)
        for v in after[u]:
            indeg[v] -= 1
            if indeg[v] > 0:
                continue
            if smallest_first:
                heapq.heappush(heap, v)
            else:
                fifo.append(v)
    return order if len(order) == n else None


def is_valid(args):
    return True  # distinct pairs and label range are checked by the EdgeList shape


def _with_cycle(n, edges, nodes):
    """Add the directed cycle nodes[0] -> nodes[1] -> ... -> nodes[0] (prereq -> course)."""
    pairs = {tuple(e) for e in edges}
    extra = [[nodes[(i + 1) % len(nodes)], nodes[i]] for i in range(len(nodes))]
    return [n, edges + [e for e in extra if tuple(e) not in pairs]]


def special(category, rng):
    if category == "no_answer":
        # A small branching DAG plus a cycle: small enough for the brute-force oracle.
        n, edges = GRAPH.build(rng.randint(4, 8), rng.randint(1, 6), rng)
        return _with_cycle(n, edges, rng.sample(range(n), rng.randint(2, n)))
    if category == "boundary_answer":
        # Largest n, with a 2-cycle between the last two courses of the order: almost
        # everything looks schedulable, so returning the partial order is wrong.
        n, edges = GRAPH.build(5000, 9000, rng)
        order = topo_order(n, edges)
        return _with_cycle(n, edges, [order[-2], order[-1]])
    if category == "anti_greedy":
        # A valid order is not enough: a plain FIFO-queue Kahn must give a different one.
        for _ in range(100):
            n, edges = GRAPH.build(rng.randint(50, 300), rng.randint(50, 600), rng)
            if topo_order(n, edges, smallest_first=False) != topo_order(n, edges):
                return [n, edges]
        raise ValueError("could not build a case where FIFO order differs")
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [4, [[1, 0], [2, 0], [3, 1], [3, 2]]],
    [2, [[0, 1], [1, 0]]],
    [1, []],
]
