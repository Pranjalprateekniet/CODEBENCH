"""Fewest coins summing to amount (unlimited supply), or -1. No guarantees beyond the shapes.

The brute force recurses once per coin taken, so "small" also bounds the amount.
repair() only balances the answers (reachable vs -1); it enforces no guarantee."""

from shapes.registry import Array, Int

CMAX, AMAX = 10**4, 10**4
COMPARATOR = "exact"
PRIMARY = "coins"
PARAMS = {
    "coins": Array(Int(1, CMAX, small=(1, 12)), length=(1, 20)),
    "amount": Int(0, AMAX, small=(0, 40)),
}


def is_valid(args):
    return True  # the shapes already enforce sizes and ranges


def repair(args, rng):
    # A random amount is rarely reachable with random large coins; make most of them
    # reachable by summing coins, so -1 does not dominate the answers.
    coins, amount = args
    if amount > 40 and rng.random() < 0.7:  # small amounts stay small for the brute force
        amount = 0
        for _ in range(rng.randint(1, 60)):
            coin = rng.choice(coins)
            if amount + coin <= AMAX:
                amount += coin
    return [coins, amount]


def is_small(args):
    coins, amount = args
    return len(coins) <= 10 and amount <= 60


def special(category, rng):
    if category == "no_answer":
        # Every coin is a multiple of g, the amount is not: -1, never 0.
        g = rng.randint(2, 50)
        coins = [g * rng.randint(1, CMAX // g) for _ in range(rng.randint(2, 20))]
        return [coins, g * rng.randint(1, AMAX // g - 1) + rng.randint(1, g - 1)]
    if category == "boundary_answer":
        # The largest possible answer: 10**4 coins of value 1.
        return [[1], AMAX]
    if category == "anti_greedy":
        # Coins m, c*m, (c+1)*m and amount 2*c*m: greedy takes c coins, the answer is 2.
        c = rng.randint(3, 40)
        m = rng.randint(1, AMAX // (2 * c))
        amount = 2 * c * m
        extra = rng.randint(0, 5) if amount < CMAX else 0
        noise = [rng.randint(amount + 1, CMAX) for _ in range(extra)]  # too big to use
        coins = [m, c * m, (c + 1) * m] + noise
        rng.shuffle(coins)
        return [coins, amount]
    raise ValueError(f"no special case for {category}")


PUBLIC = [
    [[1, 3, 4], 6],
    [[2, 5], 3],
    [[1], 0],
]
