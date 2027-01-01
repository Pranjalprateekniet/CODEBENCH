"""Reverse a singly linked list. No guarantees beyond the shape."""

from shapes.registry import Int, LinkedList

N, V = 5 * 10**4, 5000
MAX_N = 5000  # input and output are both lists; max_worst_case still uses n = 5 * 10**4
COMPARATOR = "exact"
PRIMARY = "head"
PARAMS = {"head": LinkedList(Int(-V, V), length=(0, N), max_n=MAX_N)}
SKIP = {
    "no_answer": "every list has a reversal (an empty list gives an empty list)",
    "boundary_answer": "covered by max_worst_case: the longest list",
    "anti_greedy": "reversing involves no choices a greedy method could get wrong",
}


def is_valid(args):
    return True  # the shape already enforces length and range


PUBLIC = [
    [[4, 8, 15]],
    [[]],
    [[7, 7, 1]],
]
