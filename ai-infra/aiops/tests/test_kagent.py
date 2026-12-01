"""Tests for the read-only kubectl helper. Written before kagent.py. Status: not run.

Run: python3 ai-infra/aiops/tests/test_kagent.py   (stdlib only, fake runner, no cluster)
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import kagent  # noqa: E402


class FakeRunner:
    def __init__(self, out="ok"):
        self.out, self.calls = out, []

    def __call__(self, argv, timeout):
        self.calls.append(argv)
        return self.out


class Kagent(unittest.TestCase):
    def setUp(self):
        self.audit = []
        self.run = FakeRunner()

    def call(self, cmd, out=None):
        if out is not None:
            self.run.out = out
        return kagent.run(cmd, runner=self.run, audit=self.audit.append)

    def test_allowed_read_commands_run(self):
        for cmd in ("get pods -n shop", "describe pod web-1 -n shop", "logs web-1 -n shop --previous",
                    "top pods -n shop", "events -n shop"):
            r = self.call(cmd)
            self.assertTrue(r["allowed"], cmd)
        self.assertEqual(self.run.calls[0][:3], ["kubectl", "get", "pods"])

    def test_writes_are_refused_and_never_run(self):
        for cmd in ("delete pod web-1", "apply -f x.yaml", "exec web-1 -- sh", "edit deploy web",
                    "patch deploy web -p {}", "scale deploy web --replicas=0", "cordon node1"):
            r = self.call(cmd)
            self.assertFalse(r["allowed"], cmd)
        self.assertEqual(self.run.calls, [])

    def test_secrets_are_refused(self):
        for cmd in ("get secrets -n shop", "get secret db -o yaml", "describe secret/db", "get all,secrets"):
            self.assertFalse(self.call(cmd)["allowed"], cmd)

    def test_shell_tricks_and_flags_are_refused(self):
        for cmd in ("get pods; rm -rf /", "get pods | sh", "get pods $(whoami)", "get pods `id`",
                    "get pods --kubeconfig /tmp/admin", "get pods --as system:admin", "get pods --token abc"):
            self.assertFalse(self.call(cmd)["allowed"], cmd)

    def test_every_call_is_audited(self):
        self.call("get pods")
        self.call("delete pod x")
        self.assertEqual(len(self.audit), 2)
        self.assertIn("allowed", self.audit[0])
        self.assertIn("refused", self.audit[1])

    def test_output_is_truncated(self):
        r = self.call("logs web-1", out="x" * 50000)
        self.assertLessEqual(len(r["output"]), kagent.MAX_OUTPUT + 40)
        self.assertIn("truncated", r["output"])


if __name__ == "__main__":
    unittest.main()
