class Solution:
    def can_split_teams(self, graph):
        # Naive: start a fresh two-colouring search from every player, O(n * (n + e)).
        n = len(graph)
        for start in range(n):
            team = {start: 0}
            stack = [start]
            while stack:
                u = stack.pop()
                for v in graph[u]:
                    if v not in team:
                        team[v] = 1 - team[u]
                        stack.append(v)
                    elif team[v] == team[u]:
                        return False
        return True
