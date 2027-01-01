class Solution:
    def first_solo_index(self, s):
        # Only checks that the letter does not appear again later, so it stops at the
        # last copy of a repeated letter.
        seen_later = set()
        answer = -1
        for i in range(len(s) - 1, -1, -1):
            if s[i] not in seen_later:
                answer = i
            seen_later.add(s[i])
        return answer
