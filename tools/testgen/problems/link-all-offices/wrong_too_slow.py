class Solution:
    def link_offices(self, n, cables):
        # Naive: on every merge, relabel one whole group by scanning all offices,
        # O(n * cables).
        if len(cables) < n - 1:
            return -1
        label = list(range(n))
        groups = n
        for a, b in cables:
            la, lb = label[a], label[b]
            if la != lb:
                for i in range(n):
                    if label[i] == la:
                        label[i] = lb
                groups -= 1
        return groups - 1
