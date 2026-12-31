from collections import deque
class Solution:
    def build_course_order(self, num_courses, prerequisites):
        adj = [[] for _ in range(num_courses)]
        indeg = [0] * num_courses
        for course, prereq in prerequisites:
            adj[prereq].append(course)
            indeg[course] += 1
        q = deque(i for i in range(num_courses) if indeg[i] == 0)
        order = []
        while q:
            u = q.popleft()
            order.append(u)
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return order if len(order) == num_courses else []
