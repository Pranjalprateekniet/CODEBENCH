class Solution:
    def wait_for_warmer(self, temps):
        # Only looks at the next day.
        return [1 if i + 1 < len(temps) and temps[i + 1] > t else 0 for i, t in enumerate(temps)]
