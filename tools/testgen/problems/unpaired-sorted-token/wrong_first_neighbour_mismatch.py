class Solution:
    def unpaired_token(self, tokens):
        # Returns the first value that differs from its right neighbour, which is the
        # end of a pair whenever pairs come before the single.
        for i in range(len(tokens) - 1):
            if tokens[i] != tokens[i + 1]:
                return tokens[i]
        return tokens[-1]
