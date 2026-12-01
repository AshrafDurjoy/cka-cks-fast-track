"""Graphs. Worked solutions. Status: not run.

Pattern: BFS for shortest hops, DFS or BFS for "how many connected pieces",
topological sort for "what order respects every dependency".
"""

from collections import deque


def count_islands(grid):
    """Number of groups of '1' cells joined up, down, left or right.

    Pattern: scan; on an unvisited '1', flood-fill it (BFS) and count one.
    Cost: O(rows * cols).
    Cold variant: the size of the largest island.
    """
    if not grid:
        return 0
    rows, cols = len(grid), len(grid[0])
    seen = set()
    count = 0
    for r in range(rows):
        for c in range(cols):
            if grid[r][c] == "1" and (r, c) not in seen:
                count += 1
                q = deque([(r, c)])
                seen.add((r, c))
                while q:
                    y, x = q.popleft()
                    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < rows and 0 <= nx < cols and grid[ny][nx] == "1" and (ny, nx) not in seen:
                            seen.add((ny, nx))
                            q.append((ny, nx))
    return count


def apply_order(deps):
    """deps maps a resource to the resources it depends on. Return an order that creates every
    dependency first, like Terraform's graph. Raise ValueError on a cycle.

    Pattern: Kahn's algorithm: repeatedly take nodes with no unmet dependencies.
    Cost: O(nodes + edges).
    Cold variant: the destroy order (the reverse), and the groups that can run in parallel.
    """
    nodes = set(deps)
    for ds in deps.values():
        nodes.update(ds)
    waiting = {n: set(deps.get(n, [])) for n in nodes}
    users = {n: [] for n in nodes}
    for n, ds in deps.items():
        for d in ds:
            users[d].append(n)
    ready = sorted(n for n in nodes if not waiting[n])
    order = []
    while ready:
        n = ready.pop(0)
        order.append(n)
        for u in sorted(users[n]):
            waiting[u].discard(n)
            if not waiting[u]:
                ready.append(u)
        ready.sort()
    if len(order) != len(nodes):
        raise ValueError("dependency cycle")
    return order


def fewest_hops(edges, start, goal):
    """Fewest edges from start to goal in a directed graph, or -1.

    Pattern: BFS visits nodes in order of distance.
    Cost: O(nodes + edges).
    Cold variant: return the path itself (track each node's parent).
    """
    q = deque([(start, 0)])
    seen = {start}
    while q:
        node, d = q.popleft()
        if node == goal:
            return d
        for nxt in edges.get(node, []):
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, d + 1))
    return -1
