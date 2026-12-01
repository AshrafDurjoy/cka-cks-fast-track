"""Gate pair 5: DP on grids and strings (M25). Status: not run.

Cold variant: paths with obstacles using O(cols) memory; decode_ways with '*' wildcards.
"""


def paths_with_obstacles(grid):
    """Right/down paths from top-left to bottom-right avoiding 1s. One row of DP, O(rows * cols)."""
    cols = len(grid[0])
    row = [0] * cols
    row[0] = 1 if grid[0][0] == 0 else 0
    for r in grid:
        for c in range(cols):
            if r[c] == 1:
                row[c] = 0
            elif c > 0:
                row[c] += row[c - 1]
    return row[-1]


def decode_ways(s):
    """Ways to decode digits where 1-26 map to letters. Two rolling values, O(n)."""
    if not s or s[0] == "0":
        return 0
    prev, cur = 1, 1  # ways for s[:i-1], s[:i]
    for i in range(1, len(s)):
        nxt = 0
        if s[i] != "0":
            nxt += cur
        if 10 <= int(s[i - 1:i + 1]) <= 26:
            nxt += prev
        prev, cur = cur, nxt
    return cur
