class Solution:
    def cheapest_route(self, n, flights, src, dst, k):
        # Explore every route of at most k + 1 flights.
        out = {}
        for a, b, p in flights:
            out.setdefault(a, []).append((b, p))
        best = None
        stack = [(src, 0, 0)]
        while stack:
            town, price, used = stack.pop()
            if town == dst:
                best = price if best is None else min(best, price)
                continue
            if used == k + 1:
                continue
            for b, p in out.get(town, []):
                stack.append((b, price + p, used + 1))
        return -1 if best is None else best
