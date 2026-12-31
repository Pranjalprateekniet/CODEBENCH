class Solution:
    def can_plant(self, plots: list[int], n: int) -> bool:
        count, prev_planted, size = 0, False, len(plots)
        for i in range(size):
            if plots[i] == 1:
                prev_planted = True
                continue
            next_free = i == size - 1 or plots[i + 1] == 0
            if not prev_planted and next_free:
                count += 1
                prev_planted = True
            else:
                prev_planted = False
        return count >= n
