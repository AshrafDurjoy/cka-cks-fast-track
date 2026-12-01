"""Dynamic programming (M19). Status: not run.

Pattern: define the state, the recurrence, the base case; fill a table bottom up.
Cold variant: return the coins used in coin_change, not just the count.
"""


def coin_change(coins, amount):
    """Fewest coins summing to amount, or -1. O(amount * len(coins)) time, O(amount) space."""
    inf = amount + 1
    best = [0] + [inf] * amount
    for a in range(1, amount + 1):
        for c in coins:
            if c <= a and best[a - c] + 1 < best[a]:
                best[a] = best[a - c] + 1
    return best[amount] if best[amount] != inf else -1


def longest_increasing(nums):
    """Length of the longest strictly increasing subsequence. O(n log n) with patience sorting."""
    from bisect import bisect_left
    tails = []
    for x in nums:
        i = bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return len(tails)


def word_break(s, words):
    """Can s be split into words from the list? O(n^2) checks."""
    wordset = set(words)
    ok = [True] + [False] * len(s)
    for end in range(1, len(s) + 1):
        for start in range(end):
            if ok[start] and s[start:end] in wordset:
                ok[end] = True
                break
    return ok[len(s)]
