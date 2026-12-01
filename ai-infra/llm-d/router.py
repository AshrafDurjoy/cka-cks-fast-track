"""Cache-affinity routing: send requests that share a prompt prefix to the same backend, so its
KV cache (prefix cache) is reused. A teaching stand-in for what llm-d's inference scheduler,
NVIDIA Dynamo's router and the vLLM production stack do with real cache state. Status: unit tested.

Rendezvous (highest random weight) hashing: every backend gets a score per key; the highest wins.
Removing a backend moves only its own keys. Overload spills to the next-ranked backend.
"""

import hashlib
import json

PREFIX_CHARS = 512


class NoBackend(Exception):
    pass


def prefix_key(body):
    """System prompt plus the start of the first user turn: the part that repeats across requests."""
    msgs = body.get("messages", [])
    system = "".join(m.get("content", "") for m in msgs if m.get("role") == "system")
    return (system or json.dumps(msgs[:1]))[:PREFIX_CHARS]


def _score(backend, key):
    return int(hashlib.sha256(f"{backend}|{key}".encode()).hexdigest()[:16], 16)


class Router:
    def __init__(self, backends, max_in_flight=None):
        self.backends = list(backends)
        self.down = set()
        self.in_flight = {b: 0 for b in backends}
        self.max_in_flight = max_in_flight

    def ranked(self, key):
        alive = [b for b in self.backends if b not in self.down]
        return sorted(alive, key=lambda b: _score(b, key), reverse=True)

    def pick(self, body):
        order = self.ranked(prefix_key(body))
        if not order:
            raise NoBackend("all backends are down")
        if self.max_in_flight is not None:
            for b in order:
                if self.in_flight[b] < self.max_in_flight:
                    return b
        return order[0]

    def mark_down(self, b):
        self.down.add(b)

    def mark_up(self, b):
        self.down.discard(b)
