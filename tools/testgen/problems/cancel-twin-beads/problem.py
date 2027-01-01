"""Repeatedly delete adjacent equal letters (stack reduction). Random strings over 26
letters barely change, so repair() rebuilds many inputs from mirrored blocks that
collapse in cascades."""

from shapes.registry import LOWERCASE, Str

N = 10**5
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case and specials still use 10**5
COMPARATOR = "exact"
PRIMARY = "s"
PARAMS = {"s": Str(LOWERCASE, length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every string has a final form (possibly empty)"}


def is_valid(args):
    return True  # the shape already enforces length and alphabet


def cascades(s, rng):
    """Same length as s: its own letters, with mirrored blocks (w + reversed w) spliced
    in, so whole blocks vanish one pair at a time."""
    out, i = [], 0
    while len(out) < len(s):
        if rng.random() < 0.5:
            out.append(s[i % len(s)])
            i += 1
        else:
            w = [rng.choice("abcde") for _ in range(rng.randint(1, 6))]
            out.extend(w + w[::-1])
    return "".join(out[: len(s)])


def repair(args, rng):
    (s,) = args
    return [cascades(s, rng)] if rng.random() < 0.6 else [s]


def special(category, rng):
    if category == "boundary_answer":
        # A full-length mirror: everything vanishes, one pair at a time from the middle.
        half = [rng.choice(LOWERCASE) for _ in range(N // 2)]
        return ["".join(half + half[::-1])]
    if category == "anti_greedy":
        # Odd runs (aaa) leave one letter behind, and deleting a pair joins new pairs:
        # removing whole runs, or a single left-to-right pass, gets this wrong.
        parts = []
        for _ in range(rng.randint(300, 2000)):
            c = rng.choice("abcdef")
            parts.append(c * rng.choice([1, 2, 3, 5]))
            if rng.random() < 0.3:
                parts.append(c + "x" + "x" + c)
        return ["".join(parts)[:N]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["cabbad"],
    ["xyz"],
    ["aaa"],
]
