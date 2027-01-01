class Solution:
    def can_split_teams(self, graph: list[list[int]]) -> bool:
        team = [-1] * len(graph)
        for start in range(len(graph)):
            if team[start] != -1:
                continue
            team[start] = 0
            stack = [start]
            while stack:
                u = stack.pop()
                for v in graph[u]:
                    if team[v] == -1:
                        team[v] = 1 - team[u]
                        stack.append(v)
                    elif team[v] == team[u]:
                        return False
        return True
