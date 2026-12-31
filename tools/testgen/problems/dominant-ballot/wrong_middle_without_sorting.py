class Solution:
    def dominant_ballot(self, votes):
        # The "middle of the sorted list" trick, but without sorting first.
        return votes[len(votes) // 2]
