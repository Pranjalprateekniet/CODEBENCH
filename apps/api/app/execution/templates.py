"""Compact language driver templates for single-process Judge0 execution."""

from app.execution.templates_cpp import CPP_TEMPLATE
from app.execution.templates_java import JAVA_TEMPLATE

__all__ = ["CPP_TEMPLATE", "JAVA_TEMPLATE", "PYTHON_DRIVER"]

PYTHON_DRIVER = '''\
from __future__ import annotations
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
