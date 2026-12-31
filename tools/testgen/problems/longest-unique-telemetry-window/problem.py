"""Longest substring of `events` with no repeated character. No guarantees, so no hooks."""

from shapes.registry import PRINTABLE_ASCII, Str

COMPARATOR = "exact"
PRIMARY = "events"
PARAMS = {
    "events": Str(PRINTABLE_ASCII, length=(0, 10**5)),
}
SKIP = {
    "no_answer": "every input has an answer (0 for the empty string)",
    "boundary_answer": "covered by max_worst_case: the answer equals the alphabet size (95)",
    "anti_greedy": "the sliding window is exact; there is no greedy trap",
}


def is_valid(args):
    return True  # the shape already enforces length and alphabet


PUBLIC = [
    ["abcaefgh"],
    ["zzzz"],
    ["pwwkew"],
]
