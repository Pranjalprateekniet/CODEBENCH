"""Evaluate + - * / without parentheses (truncating division). repair() replaces the
engine's random text with a random valid expression of about the same length whose
terms and running totals all stay inside 32-bit ints."""

import re

from shapes.registry import Str

N, HI = 10**5, 2**31 - 1
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case still uses 10**5 characters
COMPARATOR = "exact"
PRIMARY = "s"
PARAMS = {"s": Str("0123456789+-*/ ", length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every valid expression has a value"}
TOKEN = re.compile(r"\s*(\d+|[-+*/])")


def trunc_div(a, b):
    q = abs(a) // abs(b)
    return q if (a >= 0) == (b > 0) else -q


def evaluate(s):
    """Value of s, or None if it is malformed or leaves the 32-bit range anywhere."""
    tokens = TOKEN.findall(s)
    if "".join(tokens) != s.replace(" ", "") or not tokens or len(tokens) % 2 == 0:
        return None
    nums, ops = tokens[0::2], tokens[1::2]
    if not all(t.isdigit() and int(t) <= HI for t in nums) or any(o.isdigit() for o in ops):
        return None
    total, term = 0, int(nums[0])
    sign = 1
    for op, num in zip(ops, map(int, nums[1:])):
        if op == "*":
            term *= num
        elif op == "/":
            if num == 0:
                return None
            term = trunc_div(term, num)
        else:
            total += sign * term
            sign, term = (1 if op == "+" else -1), num
        if abs(term) > HI or abs(total) > HI + 1:
            return None
    total += sign * term
    return total if -HI - 1 <= total <= HI else None


def is_valid(args):
    return evaluate(args[0]) is not None


def expression(length, rng):
    """Random valid expression of roughly `length` characters. Terms stay below 2**30
    and the running total moves back toward zero once it passes 2**30, so every
    intermediate value fits in 32 bits."""
    cap = 2**30 - 1
    term, total, sign = rng.randint(0, 999), 0, 1
    parts = [str(term)]
    size = len(parts[0])
    while size < length:
        op = rng.choice("+-*/*/")
        if op == "*":
            f = rng.randint(0, min(99, cap // max(term, 1)))
            term *= f
        elif op == "/":
            f = rng.randint(1, 99)
            term //= f
        else:
            total += sign * term
            if abs(total) >= 2**30:
                op = "-" if total > 0 else "+"
            f = term = rng.randint(0, 10**rng.randint(1, 6))
            sign = 1 if op == "+" else -1
        sp = " " if rng.random() < 0.2 else ""
        part = f"{sp}{op}{sp}{f}"
        if size + len(part) > length:
            break  # stay within the slot's length (the shape's limit)
        parts.append(part)
        size += len(part)
    return "".join(parts)


def repair(args, rng):
    return [expression(len(args[0]), rng)]


def special(category, rng):
    if category == "boundary_answer":
        # Full length, packed with * and / chains: rewriting the string after every
        # operation costs n^2.
        return [expression(N - 50, rng)]
    if category == "anti_greedy":
        # Subtractions followed by divisions, and mixed priorities: left-to-right
        # evaluation, or flooring a negative partial result, goes wrong.
        parts = [str(rng.randint(0, 100))]
        for _ in range(rng.randint(200, 1000)):
            parts.append(f"-{rng.randint(1, 99)}/{rng.randint(2, 9)}")
            parts.append(f"+{rng.randint(1, 99)}*{rng.randint(0, 9)}")
        return ["".join(parts)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["7-3*2"],
    ["14/3*3"],
    [" 10 - 2 + 4*0 "],
]
