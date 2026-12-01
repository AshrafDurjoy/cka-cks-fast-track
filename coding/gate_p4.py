"""Gate pair 4: intervals, greedy (M25). Status: not run.

Cold variant: return which intervals to remove; rooms needed per hour of the day.
"""

import heapq


def min_rooms(meetings):
    """Fewest rooms for all meetings. Sort by start, heap of end times, O(n log n)."""
    ends = []
    for start, end in sorted(meetings):
        if ends and ends[0] <= start:
            heapq.heapreplace(ends, end)
        else:
            heapq.heappush(ends, end)
    return len(ends)


def removals_to_non_overlap(intervals):
    """Fewest removals so the rest do not overlap. Keep the earliest finishing, O(n log n)."""
    removed, last_end = 0, float("-inf")
    for start, end in sorted(intervals, key=lambda iv: iv[1]):
        if start >= last_end:
            last_end = end
        else:
            removed += 1
    return removed
