class Solution:
    def can_split_teams(self, graph):
        # Try every assignment of players to two teams.
        n = len(graph)
        for mask in range(1 << n):
            if all((mask >> i & 1) != (mask >> j & 1) for i in range(n) for j in graph[i]):
                return True
        return False
