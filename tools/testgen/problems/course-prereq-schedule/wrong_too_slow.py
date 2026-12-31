class Solution:
    def build_course_order(self, num_courses, prerequisites):
        # Naive: each round rescans every edge to find the smallest available course.
        done, order = [False] * num_courses, []
        for _ in range(num_courses):
            blocked = [False] * num_courses
            for course, prereq in prerequisites:
                if not done[prereq]:
                    blocked[course] = True
            nxt = next((c for c in range(num_courses) if not done[c] and not blocked[c]), None)
            if nxt is None:
                return []
            done[nxt] = True
            order.append(nxt)
        return order
