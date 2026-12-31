"""Is a string of ()[]{} properly nested? Random strings are almost always invalid,
so repair() turns about half the even-length inputs into valid ones (and some odd
ones into valid-plus-one-unclosed-opener), and special()
supplies the deep valid case and the count-balanced invalid one."""

from shapes.registry import Str

BRACKETS = "()[]{}"
PAIRS = {")": "(", "]": "[", "}": "{"}
CLOSER = {v: k for k, v in PAIRS.items()}
COMPARATOR = "exact"
PRIMARY = "tokens"
PARAMS = {"tokens": Str(BRACKETS, length=(1, 10**4))}
SKIP = {"no_answer": "every string is either valid or invalid"}

# No wrong_too_slow.py: at n <= 10**4 an O(n^2) pair-deleting solution (C-level
# slicing) finishes the deepest case in ~0.8 s, and max_worst_case (a cyclic
# bracket pattern) is invalid within a few characters, so any algorithm exits early.
NO_TOO_SLOW = "n <= 10**4 is too small for O(n^2) to exceed 2.5 s; max_worst_case fails fast"


def is_valid(args):
    return True  # the shape already enforces length and alphabet


def is_balanced(s):
    stack = []
    for ch in s:
        if ch in PAIRS:
            if not stack or stack.pop() != PAIRS[ch]:
                return False
        else:
            stack.append(ch)
    return not stack


def random_valid(n, rng, depth_bias=0.5):
    """A random properly nested string of even length n."""
    out, stack = [], []
    for pos in range(n):
        remaining = n - pos
        if stack and (remaining == len(stack) or rng.random() >= depth_bias):
            out.append(CLOSER[stack.pop()])
        else:
            stack.append(rng.choice("([{"))
            out.append(stack[-1])
    return "".join(out)


def mirrored(s):
    """Valid string built from the first half's bracket types, nested in order. Keeps
    the slot's pattern (e.g. all one type) visible in the opening half."""
    opens = [ch if ch in CLOSER else PAIRS[ch] for ch in s[:len(s) // 2]]
    return "".join(opens) + "".join(CLOSER[ch] for ch in reversed(opens))


def repair(args, rng):
    # Without this nearly every answer would be false.
    (s,) = args
    roll = rng.random()
    if len(s) % 2 == 0 and roll < 0.25:
        return [mirrored(s)]
    if len(s) % 2 == 0 and roll < 0.5:
        return [random_valid(len(s), rng)]
    if len(s) % 2 == 1 and roll < 0.4:
        # Valid except for one unclosed opener at the end: only the final
        # "is the stack empty?" check can reject it.
        return [random_valid(len(s) - 1, rng) + rng.choice("([{")]
    return [s]


def special(category, rng):
    if category == "boundary_answer":
        # Valid at full length, biased deep: the stack grows to thousands of entries.
        return [random_valid(10**4, rng, depth_bias=0.8)]
    if category == "anti_greedy":
        # Every bracket type is count-balanced, but two adjacent closers are swapped.
        for _ in range(100):
            s = list(random_valid(rng.randint(100, 1000) * 2, rng))
            spots = [i for i in range(len(s) - 1)
                     if s[i] in PAIRS and s[i + 1] in PAIRS and s[i] != s[i + 1]]
            if spots:
                i = rng.choice(spots)
                s[i], s[i + 1] = s[i + 1], s[i]
                return ["".join(s)]
        raise ValueError("no swappable closers found")
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["{[()]}"],
    ["([)]"],
    ["()[]{}"],
]
