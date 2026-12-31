class Solution:
    def can_split_teams(self, graph):
        # Colours only the group containing player 0 and ignores the rest.
        team = {0: 0}
        stack = [0]
        while stack:
            u = stack.pop()
            for v in graph[u]:
                if v not in team:
                    team[v] = 1 - team[u]
                    stack.append(v)
                elif team[v] == team[u]:
                    return False
        return True
