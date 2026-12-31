class Solution:
    def others_product(self, tiles: list[int]) -> list[int]:
        n = len(tiles)
        answer = [1] * n
        left = 1
        for i in range(n):
            answer[i] = left
            left *= tiles[i]
        right = 1
        for i in range(n - 1, -1, -1):
            answer[i] *= right
            right *= tiles[i]
        return answer
