"""Tests for gateway tracing and the OTLP/HTTP JSON exporter. Written before the tracer hook. Status: not run.

Run: python3 observability/otel/tests/test_tracing.py   (stdlib only)
"""

import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
sys.path.insert(0, os.path.join(ROOT, "ai-infra", "llm-gateway"))
sys.path.insert(0, os.path.join(ROOT, "observability", "otel"))
import gateway as gw  # noqa: E402
import otlp  # noqa: E402

BODY = {"model": "m", "messages": [{"role": "user", "content": "hi"}]}


def make(send, spans):
    return gw.Gateway(backends=["http://a", "http://b"], budgets={"team-a": 10_000},
                      rate=100.0, burst=100, send=send, tracer=spans.append)


class GatewaySpans(unittest.TestCase):
    def test_one_span_per_backend_attempt_same_trace(self):
        spans = []
        g = make(lambda url, body: (503, {}) if url == "http://a" else (200, {"usage": {}}), spans)
        self.assertEqual(g.handle("team-a", BODY)[0], 200)
        self.assertEqual([s["attributes"]["gateway.backend"] for s in spans], ["http://a", "http://b"])
        self.assertEqual(len({s["trace_id"] for s in spans}), 1)
        self.assertEqual([s["error"] for s in spans], [True, False])
        self.assertTrue(all(s["end_ns"] >= s["start_ns"] for s in spans))

    def test_no_span_when_precheck_rejects(self):
        spans = []
        g = make(lambda u, b: (200, {}), spans)
        self.assertEqual(g.handle("nobody", BODY)[0], 403)
        self.assertEqual(spans, [])

    def test_no_tracer_is_the_default(self):
        g = gw.Gateway(["http://a"], {"t": 10}, 10.0, 10, send=lambda u, b: (200, {}))
        self.assertIsNone(g.tracer)

    def test_team_is_a_span_attribute_not_a_metric_label_explosion(self):
        spans = []
        make(lambda u, b: (200, {}), spans).handle("team-a", BODY)
        self.assertNotIn("user_id", spans[0]["attributes"])


class Exporter(unittest.TestCase):
    def test_payload_shape(self):
        spans = []
        make(lambda u, b: (200, {}), spans).handle("team-a", BODY)
        doc = json.loads(otlp.payload(spans, service="llm-gateway"))
        rs = doc["resourceSpans"][0]
        self.assertEqual(rs["resource"]["attributes"][0], {"key": "service.name", "value": {"stringValue": "llm-gateway"}})
        s = rs["scopeSpans"][0]["spans"][0]
        self.assertEqual(len(s["traceId"]), 32)
        self.assertEqual(len(s["spanId"]), 16)
        self.assertIsInstance(s["startTimeUnixNano"], str)
        self.assertEqual(s["kind"], 3)  # client
        self.assertEqual(s["status"]["code"], 1)  # ok
        keys = {a["key"] for a in s["attributes"]}
        self.assertIn("gateway.backend", keys)

    def test_int_attributes_typed(self):
        a = otlp.attr("n", 3)
        self.assertEqual(a, {"key": "n", "value": {"intValue": "3"}})


if __name__ == "__main__":
    unittest.main()
