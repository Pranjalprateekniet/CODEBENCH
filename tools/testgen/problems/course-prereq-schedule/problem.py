"""Topological order of courses, or [] on a cycle.

The comparator is `exact`, but the statement accepts any valid order. So every
generated graph either has a cycle or a UNIQUE topological order (is_fair), and
any correct solution then matches the reference. EdgeList(chain=True) builds
exactly such graphs; the special cases add cycles.
"""

import heapq

from shapes.registry import EdgeList

COMPARATOR = "exact"
GRAPH = EdgeList(nodes=(1, 5000), edges=(0, 10**4), chain=True, order="to_from")
PRIMARY = ("numCourses", "prerequisites")
PARAMS = {PRIMARY: GRAPH}
SKIP = {"anti_greedy": "the order is forced (unique), so no greedy choice can go wrong"}


def topo_order(n, edges):
    """Smallest-label-first Kahn order, or None if there is a cycle."""
    after = [[] for _ in range(n)]
    indeg = [0] * n
    for course, prereq in edges:
        after[prereq].append(course)
        indeg[course] += 1
    heap = [v for v in range(n) if indeg[v] == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        u = heapq.heappop(heap)
        order.append(u)
        for v in after[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)
    return order if len(order) == n else None


def is_valid(args):
    return True  # distinct pairs and label range are checked by the EdgeList shape


def is_fair(args):
    """Cyclic, or acyclic with a unique order (each consecutive pair is an edge)."""
    n, edges = args
    order = topo_order(n, edges)
    if order is None:
        return True
    pairs = {(course, prereq) for course, prereq in edges}
    return all((b, a) in pairs for a, b in zip(order, order[1:]))


def _with_back_edge(graph, i, j):
    """Add an edge making the i-th course of the order depend on the later j-th one."""
    n, edges = graph
    order = topo_order(n, edges)
    return [n, edges + [[order[i], order[j]]]]


def special(category, rng):
    if category == "no_answer":
        # A small cycle somewhere in a chain: small enough for the brute-force oracle.
        graph = GRAPH.build(rng.randint(4, 8), 0, rng)
        i, j = sorted(rng.sample(range(graph[0]), 2))
        return _with_back_edge(graph, i, j)
    if category == "boundary_answer":
        # Largest n with a 2-cycle at the very end: all but two courses look schedulable,
        # so returning the partial order is wrong.
        graph = GRAPH.build(5000, 0, rng)
        return _with_back_edge(graph, 4998, 4999)
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [4, [[1, 0], [2, 0], [3, 1], [3, 2]]],
    [2, [[0, 1], [1, 0]]],
    [1, []],
]
