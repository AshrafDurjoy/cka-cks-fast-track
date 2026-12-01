"""Intervals. Worked solutions. Status: not run.

Pattern: sort by start, then sweep, merging or counting as you go.
"""


def merge(intervals):
    """Merge overlapping or touching [start, end] intervals.

    Pattern: sort by start; extend the last merged interval or start a new one.
    Cost: O(n log n).
    Cold variant: total time covered by maintenance windows.
    """
    out = []
    for s, e in sorted(intervals):
        if out and s <= out[-1][1]:
            out[-1][1] = max(out[-1][1], e)
        else:
            out.append([s, e])
    return out


def insert(intervals, new):
    """Insert `new` into sorted, non-overlapping intervals and merge as needed.

    Pattern: copy everything before, merge everything overlapping, copy everything after.
    Cost: O(n).
    Cold variant: remove an interval (a cancelled change freeze) instead.
    """
    out, i, n = [], 0, len(intervals)
    s, e = new
    while i < n and intervals[i][1] < s:
        out.append(intervals[i])
        i += 1
    while i < n and intervals[i][0] <= e:
        s, e = min(s, intervals[i][0]), max(e, intervals[i][1])
        i += 1
    out.append([s, e])
    out.extend(intervals[i:])
    return out


def max_concurrent(intervals):
    """Most intervals running at the same moment (meeting rooms, concurrent batch jobs, peak GPUs).
    An interval ending at t frees its slot before one starting at t takes it.

    Pattern: events sweep; sort (time, +1 or -1) with ends first on ties.
    Cost: O(n log n).
    Cold variant: the earliest time the peak happens.
    """
    events = []
    for s, e in intervals:
        events.append((s, 1))
        events.append((e, -1))
    events.sort(key=lambda x: (x[0], x[1]))
    cur = best = 0
    for _, d in events:
        cur += d
        best = max(best, cur)
    return best
