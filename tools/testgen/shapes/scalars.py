"""Scalar shapes: Int, Bool, Double, Str (and Char, the element of a Str).

Int, Bool, Double and Char also act as array elements, so they provide the element
methods arrays need: random, small, low, edges and spread (see sequence.py)."""

import string

from shapes.sequence import MEDIUM_N, fill, slot_length, small_length

PRINTABLE_ASCII = "".join(chr(c) for c in range(32, 127))
LOWERCASE = string.ascii_lowercase


class Int:
    wire_type = "int"

    def __init__(self, lo, hi, small=None):
        if lo > hi:
            raise ValueError("Int: lo must be <= hi")
        self.lo, self.hi = lo, hi
        self.small_range = small  # optional (lo, hi) for brute-force values, e.g. (0, 30)

    def _clip(self, values):
        return [v for v in values if self.lo <= v <= self.hi]

    def random(self, rng):
        return rng.randint(self.lo, self.hi)

    def small(self, rng):
        if self.small_range:
            return rng.randint(*self.small_range)
        near_zero = self._clip(range(-5, 6))
        return rng.choice(near_zero or range(self.lo, min(self.hi, self.lo + 10) + 1))

    def low(self, rng):
        if self.lo < 0:
            neg = rng.randint(self.lo, min(-1, self.hi))
            return rng.choice(self._clip([0, -1, self.lo, neg]))
        return rng.choice([self.lo, min(self.lo + 1, self.hi)])

    def edges(self):
        return list(dict.fromkeys(self._clip([self.lo, self.hi, 0, -1, 1])))

    def spread(self, n, rng):
        domain = self.hi - self.lo + 1
        if domain >= n:
            return rng.sample(range(self.lo, self.hi + 1), n)
        return [self.lo + i % domain for i in range(n)]

    def generate(self, slot, rng):
        if slot == "min":
            return self.lo
        if slot in ("max_values", "max_worst_case"):
            return self.hi
        if slot == "zeros_negatives":
            return self.low(rng)
        if slot == "small_nontrivial":
            return self.small(rng)
        return self.random(rng)

    generate_small = small

    def is_valid(self, value):
        # bool is a subclass of int in Python; JSON true must not pass as an int.
        is_int = isinstance(value, int) and not isinstance(value, bool)
        return is_int and self.lo <= value <= self.hi

    def category_name(self, slot):
        return slot


class Bool:
    wire_type = "boolean"

    def random(self, rng):
        return rng.random() < 0.5

    small = random

    def low(self, rng):
        return False

    def edges(self):
        return [False, True]

    def spread(self, n, rng):
        return [i % 2 == 1 for i in range(n)]

    def generate(self, slot, rng):
        if slot in ("min", "zeros_negatives"):
            return False
        if slot in ("max_values", "max_worst_case"):
            return True
        return self.random(rng)

    generate_small = random

    def is_valid(self, value):
        return isinstance(value, bool)

    def category_name(self, slot):
        return slot


class Double:
    """A float in [lo, hi]. Only usable inside double[]; there is no `double` wire type."""

    wire_type = "double"
    DIGITS = 6  # rounded so the JSON stays short and readable

    def __init__(self, lo, hi):
        self.lo, self.hi = float(lo), float(hi)

    def random(self, rng):
        return round(rng.uniform(self.lo, self.hi), self.DIGITS)

    def small(self, rng):
        return rng.choice(self.edges())

    def low(self, rng):
        return rng.choice([v for v in (0.0, -1.0, self.lo) if self.lo <= v <= self.hi] or [self.lo])

    def edges(self):
        return list(dict.fromkeys(v for v in (self.lo, self.hi, 0.0) if self.lo <= v <= self.hi))

    def spread(self, n, rng):
        return [self.random(rng) for _ in range(n)]

    def generate(self, slot, rng):
        return self.random(rng)

    generate_small = small

    def is_valid(self, value):
        is_num = isinstance(value, (int, float)) and not isinstance(value, bool)
        return is_num and self.lo <= value <= self.hi

    def category_name(self, slot):
        return slot


class Char:
    """One character from an alphabet; the element shape behind Str."""

    wire_type = "char"  # internal only: never a parameter type

    def __init__(self, alphabet):
        self.alphabet = alphabet
        # Brute-force inputs use 3 letters so repeats are common.
        self.small_pool = [c for c in "abc" if c in alphabet] or list(alphabet[:3])

    def random(self, rng):
        return rng.choice(self.alphabet)

    def small(self, rng):
        return rng.choice(self.small_pool)

    def low(self, rng):
        # "Zeros and negatives" for text: the alphabet's end characters (space, punctuation).
        return rng.choice(self.alphabet[:2] + self.alphabet[-2:])

    def edges(self):
        return [self.alphabet[0], self.alphabet[-1]]

    def spread(self, n, rng):
        order = list(self.alphabet)
        rng.shuffle(order)
        return [order[i % len(order)] for i in range(n)]

    def is_valid(self, value):
        return isinstance(value, str) and len(value) == 1 and value in self.alphabet


class Str:
    """A string of characters from one alphabet: Str(PRINTABLE_ASCII, length=(0, 10**5))."""

    wire_type = "String"
    NAMES = {"zeros_negatives": "edge_chars", "max_values": "max_edge_chars"}

    def __init__(self, alphabet, length, medium=MEDIUM_N, max_n=None):
        self.char, self.alphabet = Char(alphabet), frozenset(alphabet)
        self.lo, self.hi = length
        self.medium, self.max_n = medium, max_n  # mid-size length; MAX_N cap (see sequence)

    def generate(self, slot, rng):
        n = slot_length(slot, self.lo, self.hi, rng, self.medium, self.max_n)
        return "".join(fill(self.char, slot, n, rng))

    def generate_small(self, rng):
        return "".join(self.char.small(rng) for _ in range(small_length(self.lo, self.hi, rng)))

    def is_valid(self, value):
        return (
            isinstance(value, str)
            and self.lo <= len(value) <= self.hi
            and all(c in self.alphabet for c in value)
        )

    def category_name(self, slot):
        return self.NAMES.get(slot, slot)
