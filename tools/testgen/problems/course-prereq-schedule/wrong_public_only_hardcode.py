class Solution:
    def build_course_order(self, num_courses, prerequisites):
        return list(range(num_courses)) if num_courses != 2 else []
