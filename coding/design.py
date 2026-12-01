"""Small class design rounds (M19). Status: not run.

Pattern: pick the data structure that makes every operation O(1) or O(log n), inject the clock for tests.
Cold variant: LRU with a TTL per key; a sliding-window rate limiter.
"""

from bisect import bisect_right
from collections import OrderedDict, defaultdict
import time


class LRUCache:
    """get and put in O(1) with an ordered dict (a hash map plus a linked list)."""

    def __init__(self, capacity):
        self.capacity, self.data = capacity, OrderedDict()

    def get(self, key):
        if key not in self.data:
            return None
        self.data.move_to_end(key)
        return self.data[key]

    def put(self, key, value):
        self.data[key] = value
        self.data.move_to_end(key)
        if len(self.data) > self.capacity:
            self.data.popitem(last=False)


class TokenBucket:
    """Allow bursts up to capacity, refill at rate tokens per second."""

    def __init__(self, rate, capacity, clock=time.monotonic):
        self.rate, self.capacity, self.clock = rate, capacity, clock
        self.tokens, self.last = float(capacity), clock()

    def allow(self):
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
        self.last = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


class TimeMap:
    """Value of a key at a time: binary search over increasing timestamps."""

    def __init__(self):
        self.times, self.values = defaultdict(list), defaultdict(list)

    def set(self, key, value, ts):
        self.times[key].append(ts)
        self.values[key].append(value)

    def get(self, key, ts):
        i = bisect_right(self.times[key], ts)
        return self.values[key][i - 1] if i else ""
