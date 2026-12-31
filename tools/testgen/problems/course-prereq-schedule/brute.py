class Solution:
    def build_course_order(self, num_courses, prerequisites):
        rem = set(range(num_courses))
        order = []
        while rem:
            ready = [c for c in sorted(rem) if all(p not in rem for dst, p in prerequisites if dst == c)]
            if not ready:
                return []
            order.append(ready[0])
            rem.remove(ready[0])
        return order
