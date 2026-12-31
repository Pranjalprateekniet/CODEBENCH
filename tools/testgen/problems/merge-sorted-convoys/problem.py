"""Merge two sorted linked lists. repair() sorts both lists (the guarantee)."""

from shapes.registry import Int, LinkedList

N, V = 2 * 10**4, 10**4
MAX_N = 5000  # keeps the bundle small; max_worst_case and specials still use 2 * 10**4
COMPARATOR = "exact"
PRIMARY = "first"
PARAMS = {
    "first": LinkedList(Int(-V, V), length=(0, N), max_n=MAX_N),
    "second": LinkedList(Int(-V, V), length=(0, N)),
}


def is_valid(args):
    return all(all(a <= b for a, b in zip(lst, lst[1:])) for lst in args)


def repair(args, rng):
    return [sorted(args[0]), sorted(args[1])]


def special(category, rng):
    if category == "no_answer":
        return [[], []]  # both convoys empty: the result is empty too
    if category == "boundary_answer":
        # first is empty and second is full length: the whole result is second's tail.
        return [[], sorted(rng.randint(-V, V) for _ in range(N))]
    if category == "anti_greedy":
        # Both full length and every weight in second is heavier than all of first:
        # re-walking from the head for each insertion costs n * m steps.
        first = sorted(rng.randint(-V, 0) for _ in range(N))
        return [first, sorted(rng.randint(1, V) for _ in range(N))]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 4, 6], [2, 3, 9]],
    [[], [5]],
    [[2, 2], [-1, 2]],
]
