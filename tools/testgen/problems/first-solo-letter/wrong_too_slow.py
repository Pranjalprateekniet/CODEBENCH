class Solution:
    def first_solo_index(self, s):
        # Naive: count each letter's occurrences with a full scan, O(n^2).
        for i in range(len(s)):
            count = 0
            for j in range(len(s)):
                if s[j] == s[i]:
                    count += 1
            if count == 1:
                return i
        return -1
