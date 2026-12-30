"""Compact language driver templates for single-process Judge0 execution."""

PYTHON_DRIVER = '''\
import json, re, sys
from collections import deque

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def _to_tree(vals):
    if not vals:
        return None
    root = TreeNode(vals[0])
    q, i = deque([root]), 1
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

def _to_list(vals):
    dummy = cur = ListNode(0)
    for v in vals:
        cur.next = ListNode(v)
        cur = cur.next
    return dummy.next

def _from_list(head):
    out, seen = [], set()
    while head is not None:
        if id(head) in seen:
            raise ValueError("Cycle detected in returned ListNode")
        seen.add(id(head))
        out.append(head.val)
        head = head.next
    return out

# --- CANDIDATE START ---
{candidate_code}
# --- CANDIDATE END ---

def _resolve_method(sol, name):
    if hasattr(sol, name):
        return getattr(sol, name)
    snake = re.sub(r"([A-Z])", lambda m: "_" + m.group(1).lower(), name)
    return getattr(sol, snake)

def _run():
    cases = json.loads(sys.stdin.read())
    tree_params, list_params = {tree_param_indices}, {list_param_indices}
    sol = Solution()
    fn = _resolve_method(sol, {method_name!r})
    for idx, args in enumerate(cases):
        parsed = [
            _to_tree(a) if i in tree_params else (_to_list(a) if i in list_params else a)
            for i, a in enumerate(args)
        ]
        res = fn(*parsed)
        if {returns_tree}:
            res = _from_tree(res)
        elif {returns_list}:
            res = _from_list(res)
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

class ListNode {{
    int val;
    ListNode next;
    ListNode(int v) {{ val = v; }}
    ListNode(int v, ListNode n) {{ val = v; next = n; }}
}}

{candidate_code}

public class Main {{
    static final String DELIM = "{delimiter}";
    static List<Integer> fromList(ListNode head) {{
        List<Integer> out = new ArrayList<>();
        Set<ListNode> seen = Collections.newSetFromMap(new IdentityHashMap<>());
        while (head != null) {{
            if (!seen.add(head)) throw new IllegalStateException("Cycle detected in ListNode");
            out.add(head.val);
            head = head.next;
        }}
        return out;
    }}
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
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

struct TreeNode {{
    int val;
    TreeNode *left = nullptr;
    TreeNode *right = nullptr;
    explicit TreeNode(int v) : val(v) {{}}
}};

struct ListNode {{
    int val;
    ListNode *next = nullptr;
    explicit ListNode(int v) : val(v) {{}}
    ListNode(int v, ListNode *n) : val(v), next(n) {{}}
}};

{candidate_code}

static std::vector<int> fromList(ListNode *head) {{
    std::vector<int> out;
    std::unordered_set<ListNode*> seen;
    while (head != nullptr) {{
        if (!seen.insert(head).second) throw std::runtime_error("Cycle detected in ListNode");
        out.push_back(head->val);
        head = head->next;
    }}
    return out;
}}

int main() {{
    std::string line;
    std::getline(std::cin, line);
    std::cout << "{delimiter}:0:" << line << "\\n";
    return 0;
}}
'''

