class Solution:
    def dominant_ballot(self, votes: list[int]) -> int:
        candidate, count = votes[0], 0
        for v in votes:
            if count == 0:
                candidate = v
            count += 1 if v == candidate else -1
        return candidate
