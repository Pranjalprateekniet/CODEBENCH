class Solution:
    def next_taller(self, queries, towers):
        # Naive: for each query, find it and walk east tower by tower, O(n * m).
        out = []
        for q in queries:
            i = 0
            while towers[i] != q:
                i += 1
            found = -1
            for j in range(i + 1, len(towers)):
                if towers[j] > q:
                    found = towers[j]
                    break
            out.append(found)
        return out
