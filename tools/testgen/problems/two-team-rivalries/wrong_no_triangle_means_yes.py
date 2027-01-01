class Solution:
    def can_split_teams(self, graph):
        # Believes the only obstacle is three players who are all rivals.
        sets = [set(row) for row in graph]
        for i, row in enumerate(graph):
            for j in row:
                if sets[i] & sets[j]:
                    return False
        return True
