"""Value of a standard Roman numeral (1..3999). repair() replaces the engine's random
symbol string with a real numeral of about the same length, so length-based slots keep
their meaning (min is one symbol, max slots are the longest numerals)."""

from shapes.registry import Str

PAIRS = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
         (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
COMPARATOR = "exact"
PRIMARY = "s"
PARAMS = {"s": Str("IVXLCDM", length=(1, 15), medium=7)}  # mid slots: 7-symbol numerals
SKIP = {"no_answer": "every tablet records a number"}
NO_TOO_SLOW = "a numeral has at most 15 symbols, so every correct solution is instant"


def to_numeral(value):
    out = []
    for worth, symbols in PAIRS:
        while value >= worth:
            out.append(symbols)
            value -= worth
    return "".join(out)


NUMERALS = {to_numeral(v): v for v in range(1, 4000)}
BY_LENGTH = {}
for _text in NUMERALS:
    BY_LENGTH.setdefault(len(_text), []).append(_text)


def is_valid(args):
    return args[0] in NUMERALS


def repair(args, rng):
    # A numeral of the slot's length, or one symbol shorter so long slots have choices.
    n = len(args[0])
    pool = BY_LENGTH.get(n, []) + BY_LENGTH.get(n - 1, [])
    return [rng.choice(pool)]


def special(category, rng):
    if category == "boundary_answer":
        return [to_numeral(3999)]  # the largest value: MMMCMXCIX
    if category == "anti_greedy":
        # At least three subtractive pairs: adding every symbol overshoots, and
        # handling only IV / IX misses the rest.
        subtractive = ("CM", "CD", "XC", "XL", "IX", "IV")
        pool = [t for t in NUMERALS if sum(p in t for p in subtractive) >= 3]
        return [rng.choice(pool)]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    ["XIV"],
    ["MDCCLXXVI"],
    ["CDXLIV"],
]
