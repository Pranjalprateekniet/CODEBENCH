class Solution:
    def cheapest_route(self, n, flights, src, dst, k):
        # Naive: depth-first search over every route of at most k + 1 flights.
        out = {}
        for a, b, p in flights:
            out.setdefault(a, []).append((b, p))
        best = [None]

        def go(town, price, used):
            if town == dst:
                if best[0] is None or price < best[0]:
                    best[0] = price
                return
            if used == k + 1:
                return
            for b, p in out.get(town, []):
                go(b, price + p, used + 1)

        go(src, 0, 0)
        return -1 if best[0] is None else best[0]
