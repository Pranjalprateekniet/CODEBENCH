import heapq
class Solution:
    def build_course_order(self, num_courses: int, prerequisites: list[list[int]]) -> list[int]:
        adj = [[] for _ in range(num_courses)]
        indeg = [0] * num_courses
        for course, prereq in prerequisites:
            adj[prereq].append(course)
            indeg[course] += 1
        heap = [i for i in range(num_courses) if indeg[i] == 0]
        heapq.heapify(heap)
        order = []
        while heap:
            u = heapq.heappop(heap)
            order.append(u)
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    heapq.heappush(heap, v)
        return order if len(order) == num_courses else []
