class Solution:
    def is_valid_brackets(self, tokens):
        s = tokens
        while '()' in s or '[]' in s or '{}' in s:
            s = s.replace('()', '').replace('[]', '').replace('{}', '')
        return s == ''
