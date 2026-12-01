"""Arrays and hashing. Worked solutions. Status: not run.

Pattern: trade memory for time. A dict or set turns "have I seen X" from O(n) into O(1).
"""

from collections import Counter, defaultdict


def two_sum(nums, target):
    """Return indexes (i, j), i < j, with nums[i] + nums[j] == target, or None.

    Pattern: one pass, remember each value's index, look up the complement.
    Cost: O(n) time, O(n) memory.
    Cold variant: return every pair of indexes, not just the first.
    """
    seen = {}
    for j, x in enumerate(nums):
        if target - x in seen:
            return (seen[target - x], j)
        seen[x] = j
    return None


def group_anagrams(words):
    """Group words that are anagrams of each other.

    Pattern: a canonical key (sorted letters) maps every member of a group to one bucket.
    Cost: O(n * k log k) for n words of length k.
    Cold variant: use a 26-letter count tuple as the key instead of sorting.
    """
    groups = defaultdict(list)
    for w in words:
        groups["".join(sorted(w))].append(w)
    return list(groups.values())


def top_k_frequent(items, k):
    """Return the k most frequent items, most frequent first.

    Pattern: count, then select. Counter.most_common uses a heap for small k.
    Cost: O(n log k).
    Cold variant: do it in O(n) with bucket sort by count.
    """
    return [item for item, _ in Counter(items).most_common(k)]


def duplicate_within_k(nums, k):
    """True if the same value appears twice with indexes at most k apart.

    Pattern: remember the last index of each value.
    Cost: O(n).
    Cold variant: same, but with a set kept to the last k values (a sliding window).
    """
    last = {}
    for i, x in enumerate(nums):
        if x in last and i - last[x] <= k:
            return True
        last[x] = i
    return False
