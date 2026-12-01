"""Two pointers. Worked solutions. Status: not run.

Pattern: on sorted data, or when comparing ends, move a left and a right index towards each other.
"""


def is_palindrome(s):
    """True if s reads the same both ways, ignoring case and anything not a letter or digit.

    Pattern: skip junk from both ends, compare, move inward.
    Cost: O(n) time, O(1) memory.
    Cold variant: allow deleting at most one character.
    """
    i, j = 0, len(s) - 1
    while i < j:
        if not s[i].isalnum():
            i += 1
        elif not s[j].isalnum():
            j -= 1
        elif s[i].lower() != s[j].lower():
            return False
        else:
            i, j = i + 1, j - 1
    return True


def pair_sum_sorted(nums, target):
    """nums is sorted ascending. Return indexes (i, j) with nums[i] + nums[j] == target, or None.

    Pattern: sum too small, move left up; too big, move right down.
    Cost: O(n), no extra memory (compare two_sum, which needs a dict).
    Cold variant: count all pairs with sum below target.
    """
    i, j = 0, len(nums) - 1
    while i < j:
        s = nums[i] + nums[j]
        if s == target:
            return (i, j)
        if s < target:
            i += 1
        else:
            j -= 1
    return None


def three_sum(nums):
    """All unique triplets that sum to zero, each sorted, list sorted.

    Pattern: sort, fix one value, then two pointers on the rest. Skip duplicates.
    Cost: O(n^2).
    Cold variant: the triplet whose sum is closest to a target.
    """
    nums = sorted(nums)
    out = []
    for a in range(len(nums) - 2):
        if a and nums[a] == nums[a - 1]:
            continue
        i, j = a + 1, len(nums) - 1
        while i < j:
            s = nums[a] + nums[i] + nums[j]
            if s < 0:
                i += 1
            elif s > 0:
                j -= 1
            else:
                out.append([nums[a], nums[i], nums[j]])
                i += 1
                while i < j and nums[i] == nums[i - 1]:
                    i += 1
                j -= 1
    return out
