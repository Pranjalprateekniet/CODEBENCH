"""Is t a rearrangement of s? Random string pairs are almost never rearrangements,
so repair() turns many into shuffles, near-miss shuffles, or shuffles missing letters."""

from shapes.registry import LOWERCASE, Str

N = 5 * 10**4
COMPARATOR = "exact"
PRIMARY = "s"
PARAMS = {"s": Str(LOWERCASE, length=(1, N)), "t": Str(LOWERCASE, length=(1, N))}
SKIP = {"no_answer": "every pair is either a rearrangement or not"}


def is_valid(args):
    return True  # the shapes already enforce length and alphabet


def shuffled(s, rng):
    letters = list(s)
    rng.shuffle(letters)
    return "".join(letters)


def repair(args, rng):
    s, t = args
    roll = rng.random()
    if roll < 0.55:
        return [s, shuffled(s, rng)]
    if roll < 0.7:
        # Same length, one tile changed: only a full count comparison catches it.
        letters = list(shuffled(s, rng))
        i = rng.randrange(len(letters))
        letters[i] = rng.choice([c for c in LOWERCASE if c != letters[i]])
        return [s, "".join(letters)]
    if roll < 0.82 and len(s) > 1:
        # t uses some of s's tiles but not all of them.
        return [s, shuffled(s, rng)[:rng.randint(1, len(s) - 1)]]
    return [s, t]


def special(category, rng):
    if category == "boundary_answer":
        # Both words at full length, a true rearrangement.
        s = "".join(rng.choice(LOWERCASE) for _ in range(N))
        return [s, shuffled(s, rng)]
    if category == "anti_greedy":
        # Same letters and same length, different counts: set comparison says yes.
        n = rng.randint(500, 5000)
        s = "".join(rng.choice("abcde") for _ in range(n))
        t = list(shuffled(s, rng))
        t[t.index("a")] = "b"
        t[t.index("c")] = "d" if "a" in t else "a"
        return [s, "".join(t)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["night", "thing"],
    ["tables", "bleat"],
    ["aab", "abb"],
]
