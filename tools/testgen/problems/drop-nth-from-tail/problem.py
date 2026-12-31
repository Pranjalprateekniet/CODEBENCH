"""Remove the n-th node from the end of a linked list. repair() pulls n into [1, len]
and often picks the edge values (head, tail)."""

from shapes.registry import Int, LinkedList

N = 2 * 10**4
MAX_N = 5000  # input and output are both lists; max_worst_case still uses 2 * 10**4
COMPARATOR = "exact"
PRIMARY = "head"
PARAMS = {"head": LinkedList(Int(0, 1000), length=(1, N), max_n=MAX_N), "n": Int(1, N)}
SKIP = {"no_answer": "n never exceeds the length, so there is always a node to remove"}
NO_TOO_SLOW = "the two-pass and one-pass solutions are both O(n); nothing slower is natural"


def is_valid(args):
    head, n = args
    return n <= len(head)


def repair(args, rng):
    head, n = args
    size = len(head)
    if n > size:
        n = rng.choice([1, size, rng.randint(1, size), rng.randint(1, size)])
    return [head, n]


def special(category, rng):
    if category == "boundary_answer":
        # n equals the full length: the head itself is removed.
        head = [rng.randint(0, 1000) for _ in range(N)]
        return [head, N]
    if category == "anti_greedy":
        # n = 1 on a long list: removing "the n-th from the front" removes the head.
        return [[rng.randint(0, 1000) for _ in range(rng.randint(1000, 5000))], 1]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[4, 7, 9, 2], 2],
    [[5], 1],
    [[3, 8], 2],
]
