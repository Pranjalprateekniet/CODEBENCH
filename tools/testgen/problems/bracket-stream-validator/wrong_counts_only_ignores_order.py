class Solution:
    def is_valid_brackets(self, tokens):
        return tokens.count('(') == tokens.count(')') and tokens.count('[') == tokens.count(']') and tokens.count('{') == tokens.count('}')
