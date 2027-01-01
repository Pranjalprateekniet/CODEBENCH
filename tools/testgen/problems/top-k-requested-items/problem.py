"""The k most frequent values (any order). The top-k set must be unique, so repair()
picks k where the sorted frequencies strictly drop, or boosts the chosen top k by one
occurrence each (taken from the other values) when all frequencies tie."""

from collections import Counter

from shapes.registry import Array, Int

N, V = 10**5, 10**4
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case still uses n = 10**5
COMPARATOR = "unordered"
PRIMARY = "requests"
PARAMS = {"requests": Array(Int(-V, V), length=(1, N), max_n=MAX_N), "k": Int(1, 2 * V + 1)}
SKIP = {"no_answer": "k never exceeds the number of distinct values"}


def ranked(requests):
    return [v for v, _ in Counter(requests).most_common()]


def is_valid(args):
    requests, k = args
    counts = Counter(requests).most_common()
    return k <= len(counts) and (k == len(counts) or counts[k - 1][1] > counts[k][1])


def boost(requests, k, rng):
    """Give each of the first k ranked values one more occurrence, replacing
    occurrences of other values, so the top k strictly lead."""
    top = ranked(requests)[:k]
    chosen, out = set(top), list(requests)
    others = [i for i, v in enumerate(out) if v not in chosen]
    for v, i in zip(top, rng.sample(others, min(len(others), k)), strict=False):
        out[i] = v
    return out


def repair(args, rng):
    requests, _ = args
    freq = [c for _, c in Counter(requests).most_common()]
    drops = [i for i in range(1, len(freq)) if freq[i - 1] > freq[i]] + [len(freq)]
    if rng.random() < 0.7 or len(freq) < 3:
        k = rng.choice(drops)
    else:
        k = rng.randint(1, min(len(freq) - 1, 50))
        requests = boost(requests, k, rng)
    if not is_valid([requests, k]):  # boosting ran out of other values: fall back
        requests, k = args[0], rng.choice(drops)  # a drop point is always unique
    return [requests, k]


def special(category, rng):
    if category == "boundary_answer":
        # k equals the number of distinct values: return every value.
        values = rng.sample(range(-V, V + 1), rng.randint(500, 3000))
        requests = [v for v in values for _ in range(rng.randint(1, 4))]
        rng.shuffle(requests)
        return [requests, len(values)]
    if category == "anti_greedy":
        # The most requested numbers are neither the largest numbers nor the first ones
        # seen: early and large values appear once each.
        popular = rng.sample(range(-V, 0), 20)
        rare = rng.sample(range(1, V + 1), 500)
        requests = rare[:250] + [v for v in popular for _ in range(5)] + rare[250:]
        return [requests, 20]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[5, 5, 5, 2, 2, 9], 2],
    [[7], 1],
    [[4, -1, -1, 4, 4, 3], 1],
]
