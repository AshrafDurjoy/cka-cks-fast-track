"""Binary trees (M19). Status: not run.

Pattern: BFS by level with a queue; in-order DFS visits a BST in sorted order.
Cold variant: left side view, and kth largest.
"""

from collections import deque


class Node:
    def __init__(self, val, left=None, right=None):
        self.val, self.left, self.right = val, left, right


def build(values):
    """Build a tree from a level-order list with None for gaps."""
    if not values or values[0] is None:
        return None
    root = Node(values[0])
    q, i = deque([root]), 1
    while q and i < len(values):
        node = q.popleft()
        for side in ("left", "right"):
            if i < len(values) and values[i] is not None:
                child = Node(values[i])
                setattr(node, side, child)
                q.append(child)
            i += 1
    return root


def level_order(root):
    """Values level by level. O(n)."""
    out, q = [], deque([root] if root else [])
    while q:
        level = []
        for _ in range(len(q)):
            node = q.popleft()
            level.append(node.val)
            q.extend(c for c in (node.left, node.right) if c)
        out.append(level)
    return out


def right_side_view(root):
    """Last value of each level. O(n)."""
    return [level[-1] for level in level_order(root)]


def kth_smallest(root, k):
    """kth smallest value in a BST, iterative in-order. O(h + k)."""
    stack, node = [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        k -= 1
        if k == 0:
            return node.val
        node = node.right
    return None
