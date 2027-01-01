class Solution:
    def next_taller(self, queries, towers):
        # Reports the tallest tower east of the query instead of the first taller one.
        out = []
        for q in queries:
            east = towers[towers.index(q) + 1:]
            best = max(east, default=-1)
            out.append(best if best > q else -1)
        return out
