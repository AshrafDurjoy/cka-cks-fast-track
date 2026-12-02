"""Tests for GPU fleet health classification and remediation planning. Written before health.py.
Status: not run.

Run: python3 gpu/fleet-health/tests/test_health.py   (stdlib only)
"""

import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import health as h  # noqa: E402

DAY = 86400


def xid(node, code, ts=0, gpu="0000:3b:00"):
    return {"node": node, "kind": "xid", "code": code, "gpu": gpu, "ts": ts}


class Parse(unittest.TestCase):
    def test_kernel_line(self):
        line = "[12345.6] NVRM: Xid (PCI:0000:3b:00): 79, pid=1234, name=python, GPU has fallen off the bus."
        self.assertEqual(h.parse_kernel_line("gpu-a1", line, ts=5), xid("gpu-a1", 79, 5))

    def test_other_lines_ignored(self):
        self.assertIsNone(h.parse_kernel_line("n", "eth0: link up", ts=0))


class Classify(unittest.TestCase):
    def test_application_faults_need_no_node_action(self):
        for code in (13, 31, 43):
            self.assertEqual(h.classify([xid("n", code)])["n"]["action"], "none", code)

    def test_fell_off_bus_drains(self):
        d = h.classify([xid("n", 79)])["n"]
        self.assertEqual(d["action"], "drain")
        self.assertIn("79", d["reasons"][0])

    def test_repeat_within_a_week_escalates_to_rma(self):
        d = h.classify([xid("n", 79, 0), xid("n", 79, 3 * DAY)], now=3 * DAY)["n"]
        self.assertEqual(d["action"], "rma")

    def test_old_repeat_does_not_escalate(self):
        d = h.classify([xid("n", 48, 0), xid("n", 48, 10 * DAY)], now=10 * DAY)["n"]
        self.assertEqual(d["action"], "drain")

    def test_row_remap_pending_resets_and_failure_rmas(self):
        self.assertEqual(h.classify([{"node": "n", "kind": "remap_pending", "ts": 0}])["n"]["action"], "reset")
        self.assertEqual(h.classify([xid("n", 64)])["n"]["action"], "rma")

    def test_worst_action_wins_and_all_reasons_kept(self):
        d = h.classify([xid("n", 13), {"node": "n", "kind": "temp", "celsius": 96, "ts": 0}, xid("n", 79)])["n"]
        self.assertEqual(d["action"], "drain")
        self.assertEqual(len(d["reasons"]), 3)

    def test_unknown_xid_flags_for_review(self):
        d = h.classify([xid("n", 9999)])["n"]
        self.assertEqual(d["action"], "review")


class Plan(unittest.TestCase):
    NODES = {f"gpu-{i}": {"pool": "h100", "job": None, "checkpoint_age_s": None} for i in range(20)}

    def test_drain_budget_per_pool(self):
        decisions = {f"gpu-{i}": {"action": "drain", "reasons": ["x"]} for i in range(5)}
        steps = h.plan(decisions, self.NODES, max_drain_fraction=0.1)
        now = [s for s in steps if s["when"] == "now"]
        self.assertEqual(len(now), 2)  # 10% of 20
        self.assertTrue(all("budget" in s["when"] for s in steps if s["when"] != "now"))

    def test_never_drain_a_job_without_a_recent_checkpoint(self):
        nodes = dict(self.NODES)
        nodes["gpu-0"] = {"pool": "h100", "job": "train-70b", "checkpoint_age_s": 7200}
        steps = h.plan({"gpu-0": {"action": "drain", "reasons": ["Xid 79"]}}, nodes, max_checkpoint_age_s=1800)
        self.assertIn("checkpoint", steps[0]["when"])
        self.assertEqual(steps[0]["first"], "ask train-70b to checkpoint")

    def test_rma_is_drain_then_ticket(self):
        steps = h.plan({"gpu-3": {"action": "rma", "reasons": ["Xid 64 row remap failure"]}}, self.NODES)
        self.assertEqual(steps[0]["do"], ["cordon", "drain", "open RMA ticket"])

    def test_none_actions_dropped(self):
        self.assertEqual(h.plan({"gpu-1": {"action": "none", "reasons": []}}, self.NODES), [])


class Ticket(unittest.TestCase):
    def test_rma_text_has_evidence_and_no_secrets(self):
        t = h.rma_ticket("gpu-3", {"action": "rma", "reasons": ["Xid 79 twice in 3 days"]},
                         serial="1650924060XXX", gpu="0000:3b:00")
        for want in ("gpu-3", "1650924060XXX", "0000:3b:00", "Xid 79 twice", "nvidia-bug-report"):
            self.assertIn(want, t)


class Performance(unittest.TestCase):
    def test_100k_signals_under_one_second(self):
        sig = [xid(f"n{i % 500}", (13, 79, 48, 31)[i % 4], ts=i) for i in range(100_000)]
        t = time.perf_counter()
        out = h.classify(sig, now=100_000)
        self.assertEqual(len(out), 500)
        self.assertLess(time.perf_counter() - t, 1.0)
        json.dumps(out)


if __name__ == "__main__":
    unittest.main()
