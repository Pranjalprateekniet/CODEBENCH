class Solution:
    def wait_for_warmer(self, temps):
        # Naive: scan forward from every day, O(n^2).
        n = len(temps)
        answer = [0] * n
        for i in range(n):
            for j in range(i + 1, n):
                if temps[j] > temps[i]:
                    answer[i] = j - i
                    break
        return answer
