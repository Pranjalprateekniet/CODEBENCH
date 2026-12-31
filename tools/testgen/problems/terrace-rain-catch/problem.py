"""Total water held between terraces (each unit takes min(left max, right max) - h).
No guarantees beyond the shape. The answer stays below 10**5 * 10**4 = 10**9."""

from shapes.registry import Array, Int

N, H = 10**5, 10**4
MAX_N = 2 * 10**4  # keeps the bundle small; max_worst_case still uses n = 10**5
COMPARATOR = "exact"
PRIMARY = "heights"
PARAMS = {"heights": Array(Int(0, H), length=(1, N), max_n=MAX_N)}


def is_valid(args):
    return True  # the shape already enforces length and range


def special(category, rng):
    if category == "no_answer":
        # A single peak: heights rise, then fall, so nothing is walled in.
        n = rng.randint(1000, 5000)
        up = sorted(rng.randint(0, H) for _ in range(n))
        down = sorted((rng.randint(0, H) for _ in range(n)), reverse=True)
        return [up + down]
    if category == "boundary_answer":
        # Full-height walls at both ends of the longest row: (10**5 - 2) * 10**4 units.
        return [[H] + [0] * (N - 2) + [H]]
    if category == "anti_greedy":
        # A tall left wall over a long low basin closed by a much lower right wall:
        # counting only the left maximum (or always moving the taller side) overfills.
        n = rng.randint(2000, 8000)
        basin = [rng.randint(0, H // 10) for _ in range(n)]
        right = H // 5
        return [[H] + basin + [right] + [rng.randint(0, right) for _ in range(n // 4)]]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[3, 0, 2, 0, 4]],
    [[2, 0, 2]],
    [[5, 4, 1, 2]],
]
