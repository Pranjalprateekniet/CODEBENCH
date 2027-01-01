class Solution:
    def next_taller(self, queries, towers):
        # Searches from the west end of the row, so it may return a tower to the west.
        return [next((h for h in towers if h > q), -1) for q in queries]
