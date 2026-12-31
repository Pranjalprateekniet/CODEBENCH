"""Expand k[...] repeat groups (nested). The engine's random strings are not valid
encodings, so repair() builds a random valid encoding whose length follows the slot's
length, with the expanded size kept within 10**5."""

from shapes.registry import LOWERCASE, Str

MAX_LEN, MAX_OUT = 2000, 10**5
COMPARATOR = "exact"
PRIMARY = "s"
PARAMS = {"s": Str(LOWERCASE + "0123456789[]", length=(1, MAX_LEN), medium=100)}
SKIP = {"no_answer": "every valid encoding expands"}
NO_TOO_SLOW = "output <= 10**5 letters; even rewriting the innermost group repeatedly is fast"


def expand(s):
    """Reference expansion; returns None if s is not a valid encoding."""
    stack, cur, num = [], [], ""
    for ch in s:
        if ch.isdigit():
            num += ch
        elif ch == "[":
            if not num or num[0] == "0" or not 1 <= int(num) <= 300:
                return None
            stack.append((cur, int(num)))
            cur, num = [], ""
        elif ch == "]":
            if not stack or num:
                return None
            prev, k = stack.pop()
            cur = prev + cur * k
            if len(cur) > MAX_OUT:
                return None
        else:
            if num:
                return None
            cur.append(ch)
    return None if stack or num else "".join(cur)


def is_valid(args):
    out = expand(args[0])
    return out is not None and len(out) <= MAX_OUT


def encoding(target_len, rng, budget=MAX_OUT, depth=0):
    """A random valid encoding of about target_len characters expanding to <= budget."""
    parts, size, out_len = [], 0, 0
    while size < target_len:
        room = budget - out_len
        if room < 1:
            break
        if depth < 6 and rng.random() < 0.35 and target_len - size >= 4:
            k = rng.randint(1, min(300, room))
            inner, inner_out = encoding(rng.randint(1, max(1, (target_len - size) // 2)),
                                        rng, room // k, depth + 1)
            if not inner:
                continue
            parts.append(f"{k}[{inner}]")
            out_len += k * inner_out
        else:
            parts.append(rng.choice(LOWERCASE))
            out_len += 1
        size = sum(len(p) for p in parts)
    return "".join(parts), out_len


def repair(args, rng):
    for _ in range(20):
        s, _ = encoding(max(1, len(args[0])), rng)
        if s and len(s) <= MAX_LEN and is_valid([s]):
            return [s]
    return [rng.choice(LOWERCASE)]


def special(category, rng):
    if category == "boundary_answer":
        # Five nested groups of ten: exactly 10**5 letters out.
        return [f"10[10[10[10[10[{rng.choice(LOWERCASE)}]]]]]"]
    if category == "anti_greedy":
        # Multi-digit counts next to plain letters and back-to-back groups: reading
        # only one digit, or one level of brackets, goes wrong.
        parts = []
        for _ in range(rng.randint(5, 12)):
            a, b = rng.choice(LOWERCASE), rng.choice(LOWERCASE)
            parts.append(f"{rng.randint(10, 99)}[{a}{rng.randint(2, 9)}[{b}]]")
            parts.append(rng.choice(LOWERCASE))
        return ["".join(parts)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["2[ab]c"],
    ["3[x2[y]]"],
    ["q"],
]
