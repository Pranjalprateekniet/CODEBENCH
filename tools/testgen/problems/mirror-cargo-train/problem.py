"""Is a linked list of digits a palindrome? Random lists almost never are, so repair()
mirrors many, nearly mirrors some (one value changed), and leaves the rest."""

from shapes.registry import Int, LinkedList

N = 10**5
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case and specials use 10**5
# Share of inputs repair() mirrors; chosen so the 14 answers split 7 true / 7 false.
MIRROR_SHARE = 0.35
COMPARATOR = "exact"
PRIMARY = "head"
PARAMS = {"head": LinkedList(Int(0, 9), length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every train is either mirrored or not"}


def is_valid(args):
    return True  # the shape already enforces length and range


def mirrored(values):
    half = values[: (len(values) + 1) // 2]
    return half + half[: len(values) // 2][::-1]


def near_miss(values, rng):
    """Mirrored except one car (never the middle of an odd-length train)."""
    out = mirrored(values)
    n = len(out)
    spots = [i for i in range(n) if 2 * i != n - 1]
    if spots:
        i = rng.choice(spots)
        out[i] = (out[i] + rng.randint(1, 9)) % 10
    return out


def broken(values, rng):
    """values changed until it is not a palindrome (all-equal slots always are)."""
    out = list(values)
    while len(out) > 1 and out == out[::-1]:
        out[rng.randrange(len(out))] = rng.randint(0, 9)
    return out


def repair(args, rng):
    (head,) = args
    roll = rng.random()
    if roll < MIRROR_SHARE:
        return [mirrored(head)]
    if roll < MIRROR_SHARE + 0.25:
        return [near_miss(head, rng)]
    return [broken(head, rng)]


def special(category, rng):
    if category == "boundary_answer":
        # A full-length mirrored train: every pair must be compared.
        return [mirrored([rng.randint(0, 9) for _ in range(N)])]
    if category == "anti_greedy":
        # Even length, mirrored, and the same first and last code: misaligned halves
        # and end-only checks both disagree with the truth here.
        half = [rng.randint(0, 9) for _ in range(rng.randint(1000, 5000))]
        return [half + half[::-1]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[3, 1, 4, 1, 3]],
    [[2, 5]],
    [[7, 7]],
]
