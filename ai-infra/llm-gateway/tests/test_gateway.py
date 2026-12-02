"""Unit tests for the gateway core (no HTTP). Written before gateway.py. Status: not run.

Run: python3 ai-infra/llm-gateway/tests/test_gateway.py   (stdlib only)
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import gateway as gw  # noqa: E402


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


class RateLimit(unittest.TestCase):
    def test_bucket_allows_burst_then_refills(self):
        c = Clock()
        b = gw.TokenBucket(rate=1.0, capacity=2, clock=c)
        self.assertTrue(b.take())
        self.assertTrue(b.take())
        self.assertFalse(b.take())
        c.t = 1.0
        self.assertTrue(b.take())

    def test_limits_are_per_team(self):
        c = Clock()
        lim = gw.Limiter(rate=1.0, capacity=1, clock=c)
        self.assertTrue(lim.allow("team-a"))
        self.assertFalse(lim.allow("team-a"))
        self.assertTrue(lim.allow("team-b"))


class Budgets(unittest.TestCase):
    def test_usage_counts_against_the_team(self):
        b = gw.Budgets({"team-a": 1000})
        self.assertTrue(b.has_room("team-a"))
        b.charge("team-a", {"prompt_tokens": 600, "completion_tokens": 500})
        self.assertFalse(b.has_room("team-a"))
        self.assertEqual(b.used["team-a"], 1100)

    def test_unknown_team_has_no_budget(self):
        self.assertFalse(gw.Budgets({"team-a": 10}).has_room("team-x"))


class Routing(unittest.TestCase):
    def test_least_in_flight_wins(self):
        r = gw.Router(["http://a", "http://b"])
        r.in_flight["http://a"] = 3
        self.assertEqual(r.pick(), "http://b")

    def test_unhealthy_backend_skipped_until_cooldown(self):
        c = Clock()
        r = gw.Router(["http://a", "http://b"], cooldown=10, clock=c)
        r.mark_failed("http://a")
        self.assertEqual(r.order(), ["http://b"])
        c.t = 11
        self.assertEqual(sorted(r.order()), ["http://a", "http://b"])

    def test_all_down_still_returns_something(self):
        r = gw.Router(["http://a"], cooldown=10, clock=Clock())
        r.mark_failed("http://a")
        self.assertEqual(r.order(), ["http://a"])  # better to try than to refuse


class Handle(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.c = Clock()

    def gateway(self, backend_fn, budget=10000):
        return gw.Gateway(
            backends=["http://a", "http://b"],
            budgets={"team-a": budget},
            rate=100.0, burst=100, clock=self.c, send=backend_fn,
        )

    def test_happy_path_charges_usage(self):
        def send(url, body):
            self.calls.append(url)
            return 200, {"choices": [{"message": {"content": "hi"}}], "usage": {"prompt_tokens": 5, "completion_tokens": 2}}
        g = self.gateway(send)
        status, body = g.handle("team-a", {"model": "m", "messages": [{"role": "user", "content": "hello"}]})
        self.assertEqual(status, 200)
        self.assertEqual(g.budgets.used["team-a"], 7)

    def test_falls_back_when_first_backend_errors(self):
        def send(url, body):
            self.calls.append(url)
            if len(self.calls) == 1:
                return 503, {"error": "overloaded"}
            return 200, {"usage": {"prompt_tokens": 1, "completion_tokens": 1}}
        status, _ = self.gateway(send).handle("team-a", {"model": "m", "messages": [{"role": "user", "content": "x"}]})
        self.assertEqual(status, 200)
        self.assertEqual(len(self.calls), 2)

    def test_over_budget_is_402_and_no_backend_call(self):
        g = self.gateway(lambda u, b: self.fail("must not call"), budget=0)
        status, body = g.handle("team-a", {"model": "m", "messages": [{"role": "user", "content": "x"}]})
        self.assertEqual(status, 402)

    def test_bad_request_is_400(self):
        g = self.gateway(lambda u, b: self.fail("must not call"))
        self.assertEqual(g.handle("team-a", {"model": "m"})[0], 400)
        self.assertEqual(g.handle("team-a", {"messages": "not a list", "model": "m"})[0], 400)

    def test_unknown_team_is_403(self):
        g = self.gateway(lambda u, b: self.fail("must not call"))
        self.assertEqual(g.handle("", {"model": "m", "messages": []})[0], 403)

    def test_all_backends_fail_is_502(self):
        g = self.gateway(lambda u, b: (500, {"error": "boom"}))
        self.assertEqual(g.handle("team-a", {"model": "m", "messages": [{"role": "user", "content": "x"}]})[0], 502)

    def test_metrics_text(self):
        g = self.gateway(lambda u, b: (200, {"usage": {"prompt_tokens": 1, "completion_tokens": 1}}))
        g.handle("team-a", {"model": "m", "messages": [{"role": "user", "content": "x"}]})
        text = g.metrics()
        self.assertIn('gateway_requests_total{team="team-a",code="200"} 1', text)
        self.assertIn('gateway_tokens_total{team="team-a"} 2', text)


if __name__ == "__main__":
    unittest.main()
