class Solution:
    def best_rental(self, footfall):
        # Greedy: rent the busiest stall still allowed, again and again.
        taken, total = set(), 0
        for i in sorted(range(len(footfall)), key=lambda i: -footfall[i]):
            if i - 1 not in taken and i + 1 not in taken:
                taken.add(i)
                total += footfall[i]
        return total
