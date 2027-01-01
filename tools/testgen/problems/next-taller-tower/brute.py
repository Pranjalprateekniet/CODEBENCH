class Solution:
    def next_taller(self, queries, towers):
        out = []
        for q in queries:
            i = towers.index(q)
            out.append(next((h for h in towers[i + 1:] if h > q), -1))
        return out
