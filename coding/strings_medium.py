"""Medium string problems (M19). Status: not run.

Pattern: expand around centres; a stack of (count, prefix); a sliding window with a need counter.
Cold variant: count palindromic substrings; decode with nested letters and digits.
"""

from collections import Counter


def longest_palindrome(s):
    """Longest palindromic substring, expanding around 2n-1 centres. O(n^2)."""
    best = ""
    for i in range(len(s)):
        for lo, hi in ((i, i), (i, i + 1)):
            while lo >= 0 and hi < len(s) and s[lo] == s[hi]:
                lo, hi = lo - 1, hi + 1
            if hi - lo - 1 > len(best):
                best = s[lo + 1:hi]
    return best


def decode_string(s):
    """Expand k[...] groups, nesting allowed. O(output length)."""
    stack, cur, k = [], "", 0
    for ch in s:
        if ch.isdigit():
            k = k * 10 + int(ch)
        elif ch == "[":
            stack.append((k, cur))
            k, cur = 0, ""
        elif ch == "]":
            times, prev = stack.pop()
            cur = prev + cur * times
        else:
            cur += ch
    return cur


def min_window(s, t):
    """Smallest substring of s holding every char of t (with counts). O(len(s) + len(t))."""
    need, missing = Counter(t), len(t)
    start, best = 0, (0, float("inf"))
    for end, ch in enumerate(s, 1):
        if need[ch] > 0:
            missing -= 1
        need[ch] -= 1
        if missing == 0:
            while need[s[start]] < 0:
                need[s[start]] += 1
                start += 1
            if end - start < best[1] - best[0]:
                best = (start, end)
            need[s[start]] += 1
            missing += 1
            start += 1
    return "" if best[1] == float("inf") else s[best[0]:best[1]]
