"""Backtracking (M19). Status: not run.

Pattern: choose, recurse, un-choose. Prune as early as possible.
Cold variant: subsets with duplicates in the input, without duplicate subsets.
"""


def subsets(nums):
    """All subsets. O(n * 2^n)."""
    out, cur = [], []

    def go(i):
        if i == len(nums):
            out.append(cur[:])
            return
        go(i + 1)
        cur.append(nums[i])
        go(i + 1)
        cur.pop()

    go(0)
    return out


def permutations(nums):
    """All orderings of distinct numbers. O(n * n!)."""
    out, cur, used = [], [], [False] * len(nums)

    def go():
        if len(cur) == len(nums):
            out.append(cur[:])
            return
        for i, x in enumerate(nums):
            if not used[i]:
                used[i] = True
                cur.append(x)
                go()
                cur.pop()
                used[i] = False

    go()
    return out


def combination_sum(candidates, target):
    """Combinations (reuse allowed) summing to target."""
    cands = sorted(candidates)
    out, cur = [], []

    def go(start, left):
        if left == 0:
            out.append(cur[:])
            return
        for i in range(start, len(cands)):
            if cands[i] > left:
                break
            cur.append(cands[i])
            go(i, left - cands[i])
            cur.pop()

    go(0, target)
    return out
