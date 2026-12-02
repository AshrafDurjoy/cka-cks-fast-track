"""Tests for the node agent and the remediation runner. Written before them. Status: not run.

Run: python3 gpu/fleet-health/tests/test_agent.py   (stdlib only)
"""

import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import agent  # noqa: E402
import health  # noqa: E402
import remediate  # noqa: E402

with open(os.path.join(HERE, "fake", "kern.log")) as f:
    KERN = f.read().splitlines()


class Agent(unittest.TestCase):
    def test_fake_log_gives_drain_and_false_condition(self):
        d, argv = agent.run("gpu-a1", KERN, "kind-cka", apply=False)
        self.assertEqual(d["action"], "drain")
        cond = json.loads(argv[-1])["status"]["conditions"][0]
        self.assertEqual((cond["type"], cond["status"], cond["reason"]), ("GPUHealthy", "False", "GPUDrain"))
        self.assertIn("Xid 79", cond["message"])

    def test_patch_is_status_subresource_with_list_argv(self):
        _, argv = agent.run("gpu-a1", KERN, "kind-cka", apply=False)
        self.assertEqual(argv[:7], ["kubectl", "--context", "kind-cka", "patch", "node", "gpu-a1", "--subresource=status"])

    def test_apply_calls_runner_once_without_shell(self):
        calls = []
        agent.run("gpu-a1", KERN, "ctx", apply=True, runner=lambda argv, **kw: calls.append((argv, kw)))
        self.assertEqual(len(calls), 1)
        self.assertNotIn("shell", calls[0][1])

    def test_clean_log_is_healthy(self):
        d, argv = agent.run("gpu-a2", ["eth0: link up"], "ctx", apply=False)
        self.assertEqual(json.loads(argv[-1])["status"]["conditions"][0]["status"], "True")


class Remediate(unittest.TestCase):
    NODES = {f"gpu-{i}": {"pool": "h100", "job": None, "checkpoint_age_s": None} for i in range(10)}

    def test_dry_run_runs_nothing_but_lists_cordon_and_drain(self):
        steps = health.plan({"gpu-1": {"action": "drain", "reasons": ["Xid 79"]}}, self.NODES)
        calls = []
        out = remediate.execute(steps, "kind-cka", apply=False, runner=lambda *a, **k: calls.append(a))
        self.assertEqual(calls, [])
        self.assertEqual([a[3] for a in out], ["cordon", "drain"])
        self.assertIn("--ignore-daemonsets", out[1])

    def test_deferred_steps_are_not_run(self):
        nodes = dict(self.NODES)
        nodes["gpu-2"] = {"pool": "h100", "job": "train", "checkpoint_age_s": 9999}
        steps = health.plan({"gpu-2": {"action": "drain", "reasons": ["x"]}}, nodes)
        self.assertEqual(remediate.execute(steps, "ctx", apply=True, runner=lambda *a, **k: None), [])

    def test_never_deletes(self):
        steps = health.plan({"gpu-3": {"action": "rma", "reasons": ["Xid 64"]}}, self.NODES)
        for argv in remediate.execute(steps, "ctx", apply=False):
            self.assertNotIn("delete", argv[3])


if __name__ == "__main__":
    unittest.main()
