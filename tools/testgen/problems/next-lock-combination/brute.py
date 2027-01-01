from itertools import permutations


class Solution:
    def next_combination(self, dials):
        # List every distinct arrangement in order and take the one after dials.
        perms = sorted(set(permutations(dials)))
        i = perms.index(tuple(dials))
        return list(perms[(i + 1) % len(perms)])
