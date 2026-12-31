"""Reverse a linked list in groups of k, leaving a short trailing group as is.
Guarantee 1 <= k <= n, so repair() pulls k into range."""

from shapes.registry import Int, LinkedList

COMPARATOR = "exact"
PRIMARY = "head"
HEAD = LinkedList(Int(0, 10**4), length=(1, 5000))
PARAMS = {
    "head": HEAD,
    "k": Int(1, 5000),
}
SKIP = {"no_answer": "every list has a result"}

# No wrong_too_slow.py: n <= 5000, so even an O(n^2) re-walk-from-head solution is
# ~10**7 steps (well under 2.5 s in Python).
NO_TOO_SLOW = "n <= 5000 is too small for O(n^2) to exceed 2.5 s"


def is_valid(args):
    head, k = args
    return 1 <= k <= len(head)


def repair(args, rng):
    head, k = args
    n = len(head)
    if k > n:
        # Mix the edge values of k (1 and n) with ordinary ones.
        k = rng.choice([1, n, rng.randint(1, n), rng.randint(1, n)])
    return [head, k]


def special(category, rng):
    if category == "boundary_answer":
        # k == n at the largest n: the whole list is one group.
        head = HEAD.generate("max_random", rng)
        return [head, len(head)]
    if category == "anti_greedy":
        # The trailing group has k - 1 nodes, the most a buggy solution could reverse.
        k = rng.randint(3, 40)
        n = k * rng.randint(5, 50) + (k - 1)
        return [[rng.randint(0, 10**4) for _ in range(n)], k]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 2, 3, 4, 5], 2],
    [[1, 2, 3, 4, 5], 3],
    [[1, 2, 3], 1],
]
