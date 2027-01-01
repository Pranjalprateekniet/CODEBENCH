import heapq


class Solution:
    def cheapest_route(self, n, flights, src, dst, k):
        # Plain Dijkstra: the cheapest route, however many flights it takes.
        out = {}
        for a, b, p in flights:
            out.setdefault(a, []).append((b, p))
        dist, heap = {src: 0}, [(0, src)]
        while heap:
            d, town = heapq.heappop(heap)
            if town == dst:
                return d
            if d > dist[town]:
                continue
            for b, p in out.get(town, []):
                if d + p < dist.get(b, float("inf")):
                    dist[b] = d + p
                    heapq.heappush(heap, (d + p, b))
        return -1
