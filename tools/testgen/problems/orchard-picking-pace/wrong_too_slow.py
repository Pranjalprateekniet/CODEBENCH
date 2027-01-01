class Solution:
    def min_pace(self, trees, hours):
        # Naive: try every pace from 1 upward, O(answer * n).
        p = 1
        while True:
            need = 0
            for t in trees:
                need += (t + p - 1) // p
            if need <= hours:
                return p
            p += 1
