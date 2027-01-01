"""Number of ways to split a digit string into codes 1..26 (no leading zeros).
Random digits are unreadable at the first stray 0, and long runs of 1s and 2s
overflow int, so repair() fixes most stray zeros and breaks up long ambiguous runs
until the count fits in int."""

from shapes.registry import Str

N, HI = 100, 2**31 - 1
COMPARATOR = "exact"
PRIMARY = "s"
PARAMS = {"s": Str("0123456789", length=(1, N), medium=40)}
SKIP = {"no_answer": "covered by repair(): about a quarter of inputs keep a stray 0 (answer 0)"}


def readings(s):
    prev, cur = 1, 1 if s[0] != "0" else 0  # ways for s[:i-1] and s[:i]
    for i in range(1, len(s)):
        nxt = cur if s[i] != "0" else 0
        if s[i - 1] == "1" or (s[i - 1] == "2" and s[i] <= "6"):
            nxt += prev
        prev, cur = cur, nxt
    return cur


def is_valid(args):
    return readings(args[0]) <= HI


def repair(args, rng):
    s = list(args[0])
    if rng.random() < 0.75:  # make stray zeros readable: give them a 1 or 2 in front
        for i, ch in enumerate(s):
            if ch == "0" and (i == 0 or s[i - 1] not in "12"):
                if i == 0:
                    s[i] = rng.choice("123456789")
                else:
                    s[i - 1] = rng.choice("12")
    while readings("".join(s)) > HI:  # "58" can only be read one way, splitting runs
        i = rng.randrange(1, len(s))
        s[i - 1], s[i] = "5", "8"
    return ["".join(s)]


def special(category, rng):
    if category == "boundary_answer":
        # 45 ones: 1836311903 readings, the largest such count that fits in int.
        # Plain recursion explores every one of them.
        return ["1" * 45]
    if category == "anti_greedy":
        # Zeros right after 1 and 2 (10, 20 only read one way), 27..29 (never one code)
        # and 26 (still one code), mixed with ambiguous 1s and 2s.
        pieces = ["10", "20", "27", "28", "26", "11", "12", "21", "3"]
        parts = [rng.choice(pieces) for _ in range(30)]
        s = "".join(parts)[:N]
        while readings(s) > HI:
            s = s[:-1]
        return [s]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["113"],
    ["2101"],
    ["40"],
]
