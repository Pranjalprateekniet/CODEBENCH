class Solution:
    def next_taller(self, queries: list[int], towers: list[int]) -> list[int]:
        answer, stack = {}, []
        for h in towers:
            while stack and stack[-1] < h:
                answer[stack.pop()] = h
            stack.append(h)
        return [answer.get(q, -1) for q in queries]
