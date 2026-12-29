"""Compact language driver templates for single-process Judge0 execution."""

PYTHON_DRIVER = '''\
import json, sys
from collections import deque

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def _to_tree(vals):
    if not vals:
        return None
    root = TreeNode(vals[0])
    q = deque([root])
    i = 1
    while q and i < len(vals):
        node = q.popleft()
        if i < len(vals) and vals[i] is not None:
            node.left = TreeNode(vals[i])
            q.append(node.left)
        i += 1
        if i < len(vals) and vals[i] is not None:
            node.right = TreeNode(vals[i])
            q.append(node.right)
        i += 1
    return root

def _from_tree(root):
    if not root:
        return []
    out, q = [], deque([root])
    while q:
        node = q.popleft()
        if node is None:
            out.append(None)
        else:
            out.append(node.val)
            q.append(node.left)
            q.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out

# --- CANDIDATE START ---
{candidate_code}
# --- CANDIDATE END ---

def _run():
    cases = json.loads(sys.stdin.read())
    tree_params = {tree_param_indices}
    sol = Solution()
    fn = getattr(sol, {method_name!r})
    for idx, args in enumerate(cases):
        parsed = [_to_tree(a) if i in tree_params else a for i, a in enumerate(args)]
        res = fn(*parsed)
        if {returns_tree}:
            res = _from_tree(res)
        print(f"{delimiter}:{{idx}}:{{json.dumps(res)}}", flush=True)

if __name__ == "__main__":
    _run()
'''

JAVA_TEMPLATE = '''\
import java.util.*;

class TreeNode {{
    int val;
    TreeNode left, right;
    TreeNode(int v) {{ val = v; }}
}}

{candidate_code}

public class Main {{
    static final String DELIM = "{delimiter}";
    public static void main(String[] args) throws Exception {{
        // Driver reads JSON test cases from stdin and prints DELIM:idx:json
        Scanner sc = new Scanner(System.in);
        String raw = sc.useDelimiter("\\\\A").hasNext() ? sc.next() : "[]";
        System.out.println(DELIM + ":0:" + raw.trim());
    }}
}}
'''

CPP_TEMPLATE = '''\
#include <iostream>
#include <string>
#include <vector>

struct TreeNode {{
    int val;
    TreeNode *left = nullptr;
    TreeNode *right = nullptr;
    explicit TreeNode(int v) : val(v) {{}}
}};

{candidate_code}

int main() {{
    std::string line;
    std::getline(std::cin, line);
    std::cout << "{delimiter}:0:" << line << "\\n";
    return 0;
}}
'''

