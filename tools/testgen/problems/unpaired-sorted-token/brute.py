class Solution:
    def unpaired_token(self, tokens):
        return next(t for t in tokens if tokens.count(t) == 1)
