"""Tests for the security lesson manifests and the image-scan workflow template.
Written before the files. Status: not run. Needs PyYAML; skips without it.

Run: python3 -m unittest discover -s security/tests -t .
"""

import os
import re
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def docs(rel):
    with open(os.path.join(ROOT, rel)) as f:
        return [d for d in yaml.safe_load_all(f) if d]


@unittest.skipUnless(yaml, "PyYAML not installed")
class PodSecurity(unittest.TestCase):
    def test_namespace_enforces_restricted(self):
        ns = docs("pod-security/namespace.yaml")[0]
        labels = ns["metadata"]["labels"]
        self.assertEqual(labels["pod-security.kubernetes.io/enforce"], "restricted")
        self.assertEqual(labels["pod-security.kubernetes.io/warn"], "restricted")
        self.assertEqual(labels["pod-security.kubernetes.io/audit"], "restricted")

    def test_good_deployment_meets_restricted(self):
        dep = docs("pod-security/deployment-restricted.yaml")[0]
        pod = dep["spec"]["template"]["spec"]
        self.assertTrue(pod["securityContext"]["runAsNonRoot"])
        self.assertEqual(pod["securityContext"]["seccompProfile"]["type"], "RuntimeDefault")
        self.assertFalse(pod.get("automountServiceAccountToken", True))
        for c in pod["containers"]:
            sc = c["securityContext"]
            self.assertFalse(sc["allowPrivilegeEscalation"])
            self.assertEqual(sc["capabilities"]["drop"], ["ALL"])
            self.assertTrue(sc["readOnlyRootFilesystem"])
            self.assertRegex(c["image"], r":[0-9][\w.-]*$")
            self.assertIn("limits", c["resources"])

    def test_bad_pod_breaks_restricted_on_purpose(self):
        pod = docs("pod-security/pod-bad.yaml")[0]
        c = pod["spec"]["containers"][0]
        self.assertTrue(c.get("securityContext", {}).get("privileged", False))


@unittest.skipUnless(yaml, "PyYAML not installed")
class ImageScanWorkflow(unittest.TestCase):
    def setUp(self):
        path = os.path.join(ROOT, "ci-image-scan", "image-scan.yml")
        with open(path) as f:
            self.text = f.read()
        self.wf = yaml.safe_load(self.text)

    def test_least_privilege_permissions(self):
        self.assertEqual(self.wf["permissions"], {"contents": "read"})

    def test_scan_fails_on_high_and_critical(self):
        scan = [s for s in self.wf["jobs"]["scan"]["steps"] if "trivy" in str(s.get("uses", ""))][0]
        self.assertEqual(str(scan["with"]["exit-code"]), "1")
        self.assertEqual(scan["with"]["severity"], "CRITICAL,HIGH")
        self.assertTrue(scan["with"]["ignore-unfixed"])

    def test_every_action_is_pinned(self):
        for uses in re.findall(r"uses:\s*(\S+)", self.text):
            self.assertRegex(uses, r"@(v?\d+(\.\d+)*|[0-9a-f]{40})$", uses)


if __name__ == "__main__":
    unittest.main()
