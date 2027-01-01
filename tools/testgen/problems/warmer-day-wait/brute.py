class Solution:
    def wait_for_warmer(self, temps):
        return [next((j - i for j in range(i + 1, len(temps)) if temps[j] > t), 0)
                for i, t in enumerate(temps)]
