"""Gate pair 1: arrays (M25). Status: not run.

Cold variant: product_except_self with O(1) extra space besides the output.
"""


def product_except_self(nums):
    """Product of all other elements, no division. Prefix then suffix pass, O(n)."""
    out = [1] * len(nums)
    left = 1
    for i, x in enumerate(nums):
        out[i] = left
        left *= x
    right = 1
    for i in range(len(nums) - 1, -1, -1):
        out[i] *= right
        right *= nums[i]
    return out


def longest_consecutive(nums):
    """Longest run of consecutive integers, any order. Start only at run heads, O(n)."""
    s, best = set(nums), 0
    for x in s:
        if x - 1 not in s:
            y = x
            while y + 1 in s:
                y += 1
            best = max(best, y - x + 1)
    return best
