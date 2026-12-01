"""Gate pair 6: graph BFS (M25). Status: not run.

Cold variant: return a valid course order; return which healthy nodes are never reached.
"""

from collections import deque


def can_finish(n, prereqs):
    """True if all n courses can be taken given (course, needs) pairs. Kahn's algorithm, O(V + E)."""
    indeg, users = [0] * n, [[] for _ in range(n)]
    for course, need in prereqs:
        indeg[course] += 1
        users[need].append(course)
    q = deque(i for i in range(n) if indeg[i] == 0)
    done = 0
    while q:
        x = q.popleft()
        done += 1
        for u in users[x]:
            indeg[u] -= 1
            if indeg[u] == 0:
                q.append(u)
    return done == n


def minutes_to_spread(grid):
    """Minutes until every healthy cell is failed, or -1. Multi-source BFS, O(rows * cols)."""
    rows, cols = len(grid), len(grid[0])
    g = [row[:] for row in grid]
    q, healthy = deque(), 0
    for r in range(rows):
        for c in range(cols):
            if g[r][c] == 2:
                q.append((r, c))
            elif g[r][c] == 1:
                healthy += 1
    minutes = 0
    while q and healthy:
        for _ in range(len(q)):
            r, c = q.popleft()
            for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and g[nr][nc] == 1:
                    g[nr][nc] = 2
                    healthy -= 1
                    q.append((nr, nc))
        minutes += 1
    return minutes if healthy == 0 else -1
