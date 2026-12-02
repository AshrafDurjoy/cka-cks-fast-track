"""RBAC tests: each identity gets only what its job needs. Written before rbac.yaml. Status: not run.

Run: python3 gpu/fleet-health/tests/test_rbac.py   (skips without PyYAML)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


@unittest.skipUnless(yaml, "PyYAML not installed")
class Rbac(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(HERE, "deploy", "rbac.yaml")) as f:
            docs = list(yaml.safe_load_all(f))
        self.roles = {d["metadata"]["name"]: d["rules"] for d in docs if d["kind"] == "ClusterRole"}

    def grants(self, role):
        return {(r, v) for rule in self.roles[role] for r in rule["resources"] for v in rule["verbs"]}

    def test_agent_only_writes_node_status(self):
        writes = {g for g in self.grants("gpu-health-agent") if g[1] not in ("get", "list", "watch")}
        self.assertEqual(writes, {("nodes/status", "patch")})

    def test_remediator_evicts_but_never_deletes(self):
        g = self.grants("gpu-remediator")
        self.assertIn(("pods/eviction", "create"), g)
        self.assertIn(("nodes", "patch"), g)
        self.assertFalse(any(v in ("delete", "deletecollection", "*") for _, v in g))
        self.assertFalse(any(r in ("secrets", "*") for r, _ in g))


if __name__ == "__main__":
    unittest.main()
