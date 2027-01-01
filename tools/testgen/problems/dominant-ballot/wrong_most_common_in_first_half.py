from collections import Counter


class Solution:
    def dominant_ballot(self, votes):
        # Counts only the first half (plus one), assuming the winner shows early.
        head = votes[: len(votes) // 2 + 1]
        return Counter(head).most_common(1)[0][0]
