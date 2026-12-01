"""Heaps. Worked solutions. Status: not run.

Pattern: a heap gives the smallest item in O(log n). Use it for top-k, merging sorted streams,
and always picking the least-loaded resource.
"""

import heapq


def k_largest(nums, k):
    """The k largest numbers, largest first.

    Pattern: a min-heap of size k; anything smaller than its top cannot be in the answer.
    Cost: O(n log k).
    Cold variant: the k pods with the highest memory use from a stream of samples.
    """
    heap = []
    for x in nums:
        heapq.heappush(heap, x)
        if len(heap) > k:
            heapq.heappop(heap)
    return sorted(heap, reverse=True)


def merge_sorted(lists):
    """Merge sorted lists into one sorted list.

    Pattern: heap of (value, list index, position); pop the smallest, push its successor.
    Cost: O(N log k) for N items in k lists.
    Cold variant: merge sorted log files by timestamp, line by line.
    """
    heap = [(lst[0], i, 0) for i, lst in enumerate(lists) if lst]
    heapq.heapify(heap)
    out = []
    while heap:
        v, i, j = heapq.heappop(heap)
        out.append(v)
        if j + 1 < len(lists[i]):
            heapq.heappush(heap, (lists[i][j + 1], i, j + 1))
    return out


def schedule(jobs, nodes):
    """Assign jobs (name, cpu) in the given order, each to the node with the least load so far.
    Ties go to the node listed first. Return {job: node}.

    Pattern: heap of (load, node order, node).
    Cost: O(jobs log nodes).
    Cold variant: refuse a job when no node has room under a capacity limit.
    """
    heap = [(0, i, n) for i, n in enumerate(nodes)]
    heapq.heapify(heap)
    out = {}
    for name, cpu in jobs:
        load, i, node = heapq.heappop(heap)
        out[name] = node
        heapq.heappush(heap, (load + cpu, i, node))
    return out
