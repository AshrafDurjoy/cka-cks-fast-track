"""Gate pair 3: binary search on the answer (M25). Status: not run.

Cold variant: smallest node size so N jobs fit on K nodes (same search, different check).
"""

from bisect import bisect_left, bisect_right


def search_range(nums, target):
    """First and last index of target in a sorted list, or (-1, -1). O(log n)."""
    lo, hi = bisect_left(nums, target), bisect_right(nums, target) - 1
    return (lo, hi) if lo <= hi else (-1, -1)


def min_rate(jobs, hours):
    """Smallest whole rate so every job finishes within hours (one job per hour slot). O(n log max)."""
    lo, hi = 1, max(jobs)
    while lo < hi:
        mid = (lo + hi) // 2
        if sum(-(-j // mid) for j in jobs) <= hours:
            hi = mid
        else:
            lo = mid + 1
    return lo
