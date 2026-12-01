"""Sliding window. Worked solutions. Status: not run.

Pattern: keep a window [left, right] and its running state; grow on the right, shrink on the left.
"""

from collections import deque


def longest_unique(s):
    """Length of the longest substring with no repeated character.

    Pattern: variable window; on a repeat, jump left past the earlier copy.
    Cost: O(n).
    Cold variant: longest substring with at most 2 distinct characters.
    """
    last, left, best = {}, 0, 0
    for right, ch in enumerate(s):
        if ch in last and last[ch] >= left:
            left = last[ch] + 1
        last[ch] = right
        best = max(best, right - left + 1)
    return best


def max_window_sum(nums, k):
    """Largest sum of k consecutive numbers.

    Pattern: fixed window; add the new item, drop the old one.
    Cost: O(n).
    Cold variant: the average CPU over every 5-minute window, from per-minute samples.
    """
    if k <= 0 or k > len(nums):
        raise ValueError("k must be between 1 and len(nums)")
    cur = best = sum(nums[:k])
    for i in range(k, len(nums)):
        cur += nums[i] - nums[i - k]
        best = max(best, cur)
    return best


def rate_limit(timestamps, window, limit):
    """For sorted request times, return whether each request is allowed: at most `limit` allowed
    requests in any `window` seconds (sliding log).

    Pattern: a deque of allowed times; drop those older than the window before deciding.
    Cost: O(n).
    Cold variant: a token bucket (rate r per second, burst b) instead of a sliding log.
    """
    allowed, out = deque(), []
    for t in timestamps:
        while allowed and t - allowed[0] >= window:
            allowed.popleft()
        if len(allowed) < limit:
            allowed.append(t)
            out.append(True)
        else:
            out.append(False)
    return out
