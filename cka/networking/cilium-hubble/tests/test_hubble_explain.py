"""Tests for hubble_explain.py: read Hubble flow JSON lines, group the dropped flows and explain each in plain words.
Written before the code. Status: run on the work Mac with fixture flows. The JSON field names (verdict, drop_reason_desc,
traffic_direction, l4, source.pod_name ...) are from memory of the Hubble flow format, not checked: the docs page opened
returned only navigation.

Run: python3 cka/networking/cilium-hubble/tests/test_hubble_explain.py   (stdlib only)
"""

import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import hubble_explain as he  # noqa: E402


def flow(verdict="DROPPED", reason="POLICY_DENIED", direction="EGRESS", src=("shop", "web-1"), dst=("kube-system", "coredns-1"),
         proto="UDP", port=53, wrap=True):
    f = {"verdict": verdict, "traffic_direction": direction,
         "source": {"namespace": src[0], "pod_name": src[1]},
         "destination": {"namespace": dst[0], "pod_name": dst[1]},
         "l4": {proto: {"destination_port": port}}}
    if verdict == "DROPPED":
        f["drop_reason_desc"] = reason
    return json.dumps({"flow": f} if wrap else f)


class TestParse(unittest.TestCase):
    def test_wrapped_and_bare_lines_both_parse(self):
        flows, bad = he.parse([flow(wrap=True), flow(wrap=False)])
        self.assertEqual(len(flows), 2)
        self.assertEqual(bad, 0)

    def test_bad_lines_are_counted_not_fatal(self):
        flows, bad = he.parse(["not json", "", flow(), "{}", "[1]"])
        self.assertEqual(len(flows), 1)
        self.assertEqual(bad, 3)  # blank lines are ignored, the rest are bad

    def test_only_dropped_flows_are_kept(self):
        flows, _ = he.parse([flow(), flow(verdict="FORWARDED")])
        self.assertEqual(len(he.dropped(flows)), 1)


class TestSummary(unittest.TestCase):
    def test_same_flow_is_grouped_and_counted(self):
        flows, _ = he.parse([flow()] * 5 + [flow(port=443, proto="TCP")] * 2)
        groups = he.summarize(he.dropped(flows))
        self.assertEqual([g["count"] for g in groups], [5, 2])
        self.assertEqual(groups[0]["port"], 53)
        self.assertEqual(groups[0]["proto"], "UDP")

    def test_group_names_source_and_destination(self):
        g = he.summarize(he.dropped(he.parse([flow()])[0]))[0]
        self.assertEqual(g["source"], "shop/web-1")
        self.assertEqual(g["destination"], "kube-system/coredns-1")

    def test_missing_pod_name_falls_back_to_ip_or_unknown(self):
        raw = json.dumps({"flow": {"verdict": "DROPPED", "drop_reason_desc": "POLICY_DENIED", "traffic_direction": "INGRESS",
                                   "IP": {"source": "10.0.0.9", "destination": "10.0.0.4"}, "l4": {"TCP": {"destination_port": 8080}}}})
        g = he.summarize(he.dropped(he.parse([raw])[0]))[0]
        self.assertEqual(g["source"], "10.0.0.9")
        self.assertEqual(g["destination"], "10.0.0.4")

    def test_flow_without_l4_does_not_crash(self):
        raw = json.dumps({"flow": {"verdict": "DROPPED", "drop_reason_desc": "POLICY_DENIED"}})
        g = he.summarize(he.dropped(he.parse([raw])[0]))[0]
        self.assertEqual(g["proto"], "?")


class TestExplain(unittest.TestCase):
    def test_dns_drop_is_called_out_with_the_fix(self):
        g = he.summarize(he.dropped(he.parse([flow()])[0]))[0]
        text = he.explain(g)
        self.assertIn("DNS", text)
        self.assertIn("egress", text.lower())
        self.assertIn("53", text)

    def test_policy_denied_explains_default_deny(self):
        g = he.summarize(he.dropped(he.parse([flow(direction="INGRESS", port=8080, proto="TCP", dst=("shop", "api-1"))])[0]))[0]
        text = he.explain(g)
        self.assertIn("default deny", text.lower())
        self.assertIn("ingress", text.lower())

    def test_unknown_reason_is_shown_not_invented(self):
        g = he.summarize(he.dropped(he.parse([flow(reason="SOMETHING_NEW", port=9999, proto="TCP")])[0]))[0]
        text = he.explain(g)
        self.assertIn("SOMETHING_NEW", text)
        self.assertIn("not explained", text.lower())

    def test_report_has_totals_and_no_em_dash(self):
        lines = [flow()] * 3 + [flow(verdict="FORWARDED")] * 7 + ["junk"]
        out = he.report(lines)
        self.assertIn("3 dropped", out)
        self.assertIn("10 flows", out)
        self.assertIn("1 line", out)
        self.assertNotIn("\u2014", out)

    def test_no_drops_says_so(self):
        self.assertIn("No dropped flows", he.report([flow(verdict="FORWARDED")]))


class TestPerf(unittest.TestCase):
    def test_50000_flows_under_a_second(self):
        lines = [flow(port=1000 + (i % 50)) if i % 3 == 0 else flow(verdict="FORWARDED") for i in range(50000)]
        t = time.time()
        he.report(lines)
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
