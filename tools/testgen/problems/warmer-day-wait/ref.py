class Solution:
    def wait_for_warmer(self, temps: list[int]) -> list[int]:
        answer, stack = [0] * len(temps), []
        for i, t in enumerate(temps):
            while stack and temps[stack[-1]] < t:
                j = stack.pop()
                answer[j] = i - j
            stack.append(i)
        return answer
