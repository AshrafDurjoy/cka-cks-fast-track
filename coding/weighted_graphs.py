"""Weighted graphs, union-find, grid BFS (M19). Status: not run.

Pattern: Dijkstra with a heap for non-negative weights; union-find for connectivity; BFS for unweighted shortest paths.
Cold variant: network_delay returning the path to the slowest node.
"""

import heapq
from collections import defaultdict, deque


def network_delay(edges, source):
    """Time for a signal from source to reach every node, or -1. O(E log V)."""
    graph, nodes = defaultdict(list), set()
    for u, v, w in edges:
        graph[u].append((v, w))
        nodes.update((u, v))
    dist, heap = {}, [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if u in dist:
            continue
        dist[u] = d
        for v, w in graph[u]:
            if v not in dist:
                heapq.heappush(heap, (d + w, v))
    return max(dist.values()) if len(dist) == len(nodes | {source}) else -1


def components(n, edges):
    """Connected components among n nodes, union-find with path halving."""
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    count = n
    for a, b in edges:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            count -= 1
    return count


def grid_shortest_path(grid):
    """Steps from top-left to bottom-right through '.' cells, or -1. O(rows * cols)."""
    rows, cols = len(grid), len(grid[0])
    if grid[0][0] != "." or grid[-1][-1] != ".":
        return -1
    q, seen = deque([(0, 0, 0)]), {(0, 0)}
    while q:
        r, c, d = q.popleft()
        if (r, c) == (rows - 1, cols - 1):
            return d
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == "." and (nr, nc) not in seen:
                seen.add((nr, nc))
                q.append((nr, nc, d + 1))
    return -1
