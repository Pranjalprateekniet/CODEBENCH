class Solution:
    def dominant_ballot(self, votes):
        for v in votes:
            if votes.count(v) * 2 > len(votes):
                return v
        return None
