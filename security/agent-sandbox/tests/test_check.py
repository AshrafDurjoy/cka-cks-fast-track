"""Tests for the sandbox policy checker. Written before check_sandbox.py. Status: not run.

Run: python3 security/agent-sandbox/tests/test_check.py   (YAML tests skip without PyYAML)
"""

import copy
import glob
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import check_sandbox as c  # noqa: E402

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

GOOD_POD = {
    "runtimeClassName": "gvisor",
    "automountServiceAccountToken": False,
    "securityContext": {"runAsNonRoot": True, "seccompProfile": {"type": "RuntimeDefault"}},
    "containers": [{
        "name": "py", "image": "python:3.12-slim",
        "securityContext": {"allowPrivilegeEscalation": False, "readOnlyRootFilesystem": True,
                            "capabilities": {"drop": ["ALL"]}},
        "resources": {"limits": {"cpu": "1", "memory": "1Gi"}},
    }],
}
DENY_EGRESS = {"kind": "NetworkPolicy", "metadata": {"namespace": "agent-sandbox"},
               "spec": {"podSelector": {}, "policyTypes": ["Egress"]}}


def template(pod):
    return {"apiVersion": "extensions.agents.x-k8s.io/v1beta1", "kind": "SandboxTemplate",
            "metadata": {"name": "t", "namespace": "agent-sandbox"}, "spec": {"podTemplate": {"spec": pod}}}


class Rules(unittest.TestCase):
    def test_good_template_passes(self):
        self.assertEqual(c.check([template(GOOD_POD), DENY_EGRESS]), [])

    def test_each_rule_fires(self):
        cases = {
            "runtimeClassName": lambda p: p.pop("runtimeClassName"),
            "service account token": lambda p: p.update(automountServiceAccountToken=True),
            "hostPath": lambda p: p.update(volumes=[{"name": "h", "hostPath": {"path": "/"}}]),
            "hostNetwork": lambda p: p.update(hostNetwork=True),
            "readOnlyRootFilesystem": lambda p: p["containers"][0]["securityContext"].pop("readOnlyRootFilesystem"),
            "drop ALL": lambda p: p["containers"][0]["securityContext"].update(capabilities={"drop": ["NET_RAW"]}),
            "privilege escalation": lambda p: p["containers"][0]["securityContext"].pop("allowPrivilegeEscalation"),
            "memory limit": lambda p: p["containers"][0]["resources"]["limits"].pop("memory"),
            "runAsNonRoot": lambda p: p["securityContext"].pop("runAsNonRoot"),
        }
        for word, breakit in cases.items():
            pod = copy.deepcopy(GOOD_POD)
            breakit(pod)
            found = c.check([template(pod), DENY_EGRESS])
            self.assertTrue(any(word in f for f in found), (word, found))

    def test_missing_default_deny_egress(self):
        found = c.check([template(GOOD_POD)])
        self.assertTrue(any("default-deny egress" in f for f in found), found)

    def test_plain_pod_and_runc_runtime_rejected(self):
        pod = copy.deepcopy(GOOD_POD)
        pod["runtimeClassName"] = "runc"
        doc = {"kind": "Pod", "metadata": {"name": "p", "namespace": "agent-sandbox"}, "spec": pod}
        self.assertTrue(any("runtimeClassName" in f for f in c.check([doc, DENY_EGRESS])))

    def test_unrelated_kinds_ignored(self):
        self.assertEqual(c.check([{"kind": "ConfigMap", "metadata": {"namespace": "x"}}]), [])


@unittest.skipUnless(yaml, "PyYAML not installed")
class Shipped(unittest.TestCase):
    def test_lab_manifests_pass(self):
        docs = []
        for p in sorted(glob.glob(os.path.join(HERE, "manifests", "*.yaml"))):
            with open(p) as f:
                docs += [d for d in yaml.safe_load_all(f) if d]
        self.assertEqual(c.check(docs), [])
        kinds = {d["kind"] for d in docs}
        self.assertTrue({"RuntimeClass", "SandboxTemplate", "SandboxWarmPool", "SandboxClaim", "NetworkPolicy"} <= kinds)

    def test_bad_example_fails(self):
        with open(os.path.join(HERE, "examples", "bad-sandbox.yaml")) as f:
            self.assertGreaterEqual(len(c.check(list(yaml.safe_load_all(f)))), 5)


class Performance(unittest.TestCase):
    def test_10k_templates_under_one_second(self):
        docs = [template(GOOD_POD) for _ in range(10_000)] + [DENY_EGRESS]
        t = time.perf_counter()
        self.assertEqual(c.check(docs), [])
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
