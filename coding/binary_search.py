"""Binary search. Worked solutions. Status: not run.

Pattern: halve a sorted or monotonic search space each step. Write the loop invariant first.
"""


def search(nums, target):
    """Index of target in sorted nums, or -1.

    Pattern: classic lo <= hi loop.
    Cost: O(log n).
    Cold variant: the leftmost index where target could be inserted (bisect_left).
    """
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1


def first_bad(n, is_bad):
    """Versions 1..n; once a version is bad every later one is. Return the first bad version.

    Pattern: search on a yes/no answer that flips once (git bisect, finding the breaking release).
    Cost: O(log n) calls to is_bad.
    Cold variant: the smallest node count that keeps p95 latency under a target, given a test function.
    """
    lo, hi = 1, n
    while lo < hi:
        mid = (lo + hi) // 2
        if is_bad(mid):
            hi = mid
        else:
            lo = mid + 1
    return lo


def search_rotated(nums, target):
    """Index of target in a sorted list rotated at an unknown point, or -1. No duplicates.

    Pattern: one half is always sorted; decide which, then whether target is inside it.
    Cost: O(log n).
    Cold variant: find the rotation point (index of the minimum).
    """
    lo, hi = 0, len(nums) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if nums[mid] == target:
            return mid
        if nums[lo] <= nums[mid]:
            if nums[lo] <= target < nums[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
        else:
            if nums[mid] < target <= nums[hi]:
                lo = mid + 1
            else:
                hi = mid - 1
    return -1
