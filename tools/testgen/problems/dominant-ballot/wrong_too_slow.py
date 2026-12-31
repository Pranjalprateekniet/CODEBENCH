class Solution:
    def dominant_ballot(self, votes):
        # Naive: count every candidate with a full scan, O(n^2).
        n = len(votes)
        for v in votes:
            count = 0
            for w in votes:
                if w == v:
                    count += 1
            if count * 2 > n:
                return v
        return votes[0]
