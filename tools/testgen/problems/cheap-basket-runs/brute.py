class Solution:
    def count_cheap_runs(self, prices, k):
        count = 0
        for i in range(len(prices)):
            prod = 1
            for j in range(i, len(prices)):
                prod *= prices[j]
                count += prod < k
        return count
