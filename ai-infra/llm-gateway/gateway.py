"""LLM gateway core: per-team rate limits and token budgets, least-in-flight routing with
fallback, and Prometheus metrics. No HTTP here, so it is fully unit tested. Status: unit tested.
The HTTP server with streaming is server.py.
"""

import json
import os
import time
from collections import defaultdict


class TokenBucket:
    def __init__(self, rate, capacity, clock=time.monotonic):
        self.rate, self.capacity, self.clock = rate, capacity, clock
        self.tokens, self.last = float(capacity), clock()

    def take(self):
        now = self.clock()
        self.tokens = min(self.capacity, self.tokens + (now - self.last) * self.rate)
        self.last = now
        if self.tokens >= 1:
            self.tokens -= 1
            return True
        return False


class Limiter:
    def __init__(self, rate, capacity, clock=time.monotonic):
        self.buckets = defaultdict(lambda: TokenBucket(rate, capacity, clock))

    def allow(self, team):
        return self.buckets[team].take()


class Budgets:
    """Token budget per team per period; reset() is called by the period job."""

    def __init__(self, limits):
        self.limits, self.used = dict(limits), defaultdict(int)

    def has_room(self, team):
        return team in self.limits and self.used[team] < self.limits[team]

    def charge(self, team, usage):
        self.used[team] += int(usage.get("prompt_tokens", 0)) + int(usage.get("completion_tokens", 0))

    def reset(self):
        self.used.clear()


class Router:
    def __init__(self, backends, cooldown=30, clock=time.monotonic):
        self.backends, self.cooldown, self.clock = list(backends), cooldown, clock
        self.in_flight = {b: 0 for b in backends}
        self.failed_at = {}

    def healthy(self, b):
        t = self.failed_at.get(b)
        return t is None or self.clock() - t >= self.cooldown

    def order(self):
        ok = [b for b in self.backends if self.healthy(b)] or list(self.backends)
        return sorted(ok, key=lambda b: (self.in_flight[b], self.backends.index(b)))

    def pick(self):
        return self.order()[0]

    def mark_failed(self, b):
        self.failed_at[b] = self.clock()

    def mark_ok(self, b):
        self.failed_at.pop(b, None)


def valid(body):
    return isinstance(body, dict) and isinstance(body.get("model"), str) and isinstance(body.get("messages"), list)


class Gateway:
    def __init__(self, backends, budgets, rate, burst, send, clock=time.monotonic, cooldown=30, tracer=None):
        self.router = Router(backends, cooldown, clock)
        self.budgets = Budgets(budgets)
        self.limiter = Limiter(rate, burst, clock)
        self.send = send  # send(url, body) -> (status, json_body)
        self.requests = defaultdict(int)
        self.tokens = defaultdict(int)
        self.tracer = tracer  # tracer(span_dict) per backend call; see observability/otel/otlp.py

    def _count(self, team, code):
        self.requests[(team or "unknown", code)] += 1
        return code

    def precheck(self, team, body):
        """The checks that run before any backend call; (200, None) when all pass."""
        if not team or team not in self.budgets.limits:
            return self._count(team, 403), {"error": "unknown team"}
        if not valid(body):
            return self._count(team, 400), {"error": "need model (string) and messages (list)"}
        if not self.budgets.has_room(team):
            return self._count(team, 402), {"error": "token budget used up for this period"}
        if not self.limiter.allow(team):
            return self._count(team, 429), {"error": "rate limited"}
        return 200, None

    def charge_stream_line(self, team, line):
        """Server-sent event line; the OpenAI-style final chunk may carry usage."""
        if not line.startswith(b"data: {"):
            return
        try:
            usage = json.loads(line[6:]).get("usage") or {}
        except ValueError:
            return
        if usage:
            self.budgets.charge(team, usage)
            self.tokens[team] += int(usage.get("prompt_tokens", 0)) + int(usage.get("completion_tokens", 0))

    def handle(self, team, body):
        status, err = self.precheck(team, body)
        if status != 200:
            return status, err
        trace_id = os.urandom(16).hex() if self.tracer else None
        for attempt, url in enumerate(self.router.order()):
            self.router.in_flight[url] += 1
            start = time.time_ns()
            try:
                status, resp = self.send(url, body)
            except OSError:
                status, resp = 599, {"error": "backend unreachable"}
            finally:
                self.router.in_flight[url] -= 1
            if self.tracer:
                self.tracer({"trace_id": trace_id, "span_id": os.urandom(8).hex(), "name": "backend call",
                             "start_ns": start, "end_ns": time.time_ns(), "error": status >= 500,
                             "attributes": {"gateway.team": team, "gateway.backend": url,
                                            "gateway.attempt": attempt, "http.response.status_code": status,
                                            "gen_ai.request.model": body.get("model")}})
            if status < 500:
                self.router.mark_ok(url)
                usage = resp.get("usage", {}) if isinstance(resp, dict) else {}
                self.budgets.charge(team, usage)
                self.tokens[team] += int(usage.get("prompt_tokens", 0)) + int(usage.get("completion_tokens", 0))
                return self._count(team, status), resp
            self.router.mark_failed(url)
        return self._count(team, 502), {"error": "all backends failed"}

    def metrics(self):
        lines = ["# TYPE gateway_requests_total counter"]
        for (team, code), n in sorted(self.requests.items()):
            lines.append(f'gateway_requests_total{{team="{team}",code="{code}"}} {n}')
        lines.append("# TYPE gateway_tokens_total counter")
        for team, n in sorted(self.tokens.items()):
            lines.append(f'gateway_tokens_total{{team="{team}"}} {n}')
        lines.append("# TYPE gateway_backend_in_flight gauge")
        for b, n in self.router.in_flight.items():
            lines.append(f'gateway_backend_in_flight{{backend="{b}"}} {n}')
        return "\n".join(lines) + "\n"
