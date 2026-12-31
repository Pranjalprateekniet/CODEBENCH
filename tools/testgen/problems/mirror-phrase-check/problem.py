"""Is s a palindrome once only letters and digits are kept, case ignored? Random
strings almost never are, so repair() mirrors about half of them, nearly mirrors some
more, and breaks the rest, keeping the punctuation layout of the slot."""

from shapes.registry import PRINTABLE_ASCII, Str

N = 2 * 10**5
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case still uses n = 2 * 10**5
ALNUM = [c for c in PRINTABLE_ASCII if c.isalnum()]
COMPARATOR = "exact"
PRIMARY = "s"
PARAMS = {"s": Str(PRINTABLE_ASCII, length=(1, N), max_n=MAX_N)}
SKIP = {"no_answer": "every string is either a mirror phrase or not"}


def is_valid(args):
    return True  # the shape already enforces length and alphabet


def recase(ch, rng):
    return ch.upper() if rng.random() < 0.5 else ch.lower()


def mirrored(s, rng):
    """Copy each kept character onto its partner from the other end (random case)."""
    chars = list(s)
    keep = [i for i, c in enumerate(chars) if c.isalnum()]
    for k in range(len(keep) // 2):
        chars[keep[-1 - k]] = recase(chars[keep[k]], rng)
    return "".join(chars)


def is_mirror(s):
    kept = [c.lower() for c in s if c.isalnum()]
    return kept == kept[::-1]


def broken(s, rng):
    """Change random characters to letters or digits until s stops mirroring.
    Slots like all-equal or punctuation-only strings would otherwise always be true."""
    chars = list(s)
    for _ in range(50):
        if not is_mirror(chars):
            break
        chars[rng.randrange(len(chars))] = rng.choice(ALNUM)
    return "".join(chars)


def repair(args, rng):
    (s,) = args
    roll = rng.random()
    if roll < 0.545:  # about half; the exact cut keeps the 14 answers at 7 true / 7 false
        return [mirrored(s, rng)]
    keep = [i for i, c in enumerate(s) if c.isalnum()]
    if roll < 0.65 and len(keep) >= 2:
        # Mirrored except one kept character: the comparison must reach it.
        chars = list(mirrored(s, rng))
        i = rng.choice(keep)
        chars[i] = rng.choice([c for c in ALNUM if c.lower() != chars[i].lower()])
        return ["".join(chars)]
    return [broken(s, rng)]


def special(category, rng):
    if category == "boundary_answer":
        # Full length, heavy punctuation, and a true mirror phrase.
        s = "".join(rng.choice(ALNUM) if rng.random() < 0.4 else rng.choice(" ,.!?-'")
                    for _ in range(N))
        return [mirrored(s, rng)]
    if category == "anti_greedy":
        # The letters alone mirror, but one digit sits off-centre: dropping digits
        # (letters only) wrongly says yes.
        half = "".join(rng.choice("abcdefXYZ") for _ in range(rng.randint(200, 2000)))
        s = half + " " + half[::-1].swapcase()
        cut = rng.randrange(len(half))
        return [s[:cut] + "7" + s[cut:]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["Step on no pets!"],
    ["Hello, world"],
    [" ,.!"],
]
