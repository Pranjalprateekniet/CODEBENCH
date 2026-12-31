"""For each queried height, the first taller tower to its east (or -1). Heights are
distinct and queries are a subset, so repair() de-duplicates towers and samples the
queries from them."""

from shapes.registry import Array, Int

N, V = 4 * 10**4, 10**5
MAX_N = 5000  # keeps the bundle small; max_worst_case and specials still use 4 * 10**4
COMPARATOR = "exact"
PRIMARY = "towers"
PARAMS = {
    "queries": Array(Int(0, V), length=(1, N)),
    "towers": Array(Int(0, V), length=(1, N), max_n=MAX_N),
}
SKIP = {"no_answer": "every query has an answer (-1 when nothing taller lies east)"}


def is_valid(args):
    queries, towers = args
    tower_set = set(towers)
    return (len(tower_set) == len(towers) and len(set(queries)) == len(queries)
            and len(queries) <= len(towers) and all(q in tower_set for q in queries))


def distinct(values, rng):
    """Replace repeated heights with unused ones, keeping first occurrences in place."""
    used, out = set(), []
    for v in values:
        while v in used:
            v = rng.randint(0, V)
        used.add(v)
        out.append(v)
    return out


def repair(args, rng):
    queries, towers = args
    towers = distinct(towers, rng)
    return [rng.sample(towers, min(len(queries), len(towers))), towers]


def special(category, rng):
    if category == "boundary_answer":
        # Full length, heights falling west to east, every tower queried: all answers
        # are -1, and scanning east from each query walks the whole rest of the row.
        towers = sorted(rng.sample(range(V + 1), N), reverse=True)
        return [rng.sample(towers, N), towers]
    if category == "anti_greedy":
        # Saw-tooth heights: the first taller tower is usually not the tallest one east.
        n = rng.randint(1000, 5000)
        towers = rng.sample(range(V + 1), n)
        towers.sort(key=lambda h: (h % 7, h))
        return [rng.sample(towers, n // 2), towers]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[3, 2], [2, 5, 3, 8, 1]],
    [[9], [4, 9]],
    [[2, 7, 6], [6, 2, 7, 9, 1]],
]
