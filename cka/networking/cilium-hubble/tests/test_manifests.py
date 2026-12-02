"""Tests for the Cilium and Hubble lab files, written before them. Status: run on the work Mac, no cluster.

Run: python3 cka/networking/cilium-hubble/tests/test_manifests.py   (needs PyYAML, as the other manifest tests do)
"""

import os
import subprocess
import unittest

import yaml

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(HERE, name)) as f:
        return [d for d in yaml.safe_load_all(f) if d]


def policy_of(docs):
    return next(d for d in docs if d["kind"] == "NetworkPolicy")


class TestKind(unittest.TestCase):
    def test_default_cni_is_disabled_so_cilium_can_be_the_cni(self):
        cfg = load("kind-config.yaml")[0]
        self.assertTrue(cfg["networking"]["disableDefaultCNI"])

    def test_one_control_plane_and_two_workers(self):
        roles = [n["role"] for n in load("kind-config.yaml")[0]["nodes"]]
        self.assertEqual(sorted(roles), ["control-plane", "worker", "worker"])


class TestPolicies(unittest.TestCase):
    def test_broken_policy_selects_client_and_allows_only_web(self):
        p = policy_of(load("policy-broken.yaml"))
        self.assertIn("Egress", p["spec"]["policyTypes"])
        self.assertEqual(p["spec"]["podSelector"]["matchLabels"], {"app": "client"})
        ports = [pt.get("port") for r in p["spec"]["egress"] for pt in r.get("ports", [])]
        self.assertNotIn(53, ports)
        self.assertIn(80, ports)

    def test_fixed_policy_allows_dns_over_udp_and_tcp_to_kube_dns(self):
        p = policy_of(load("policy-fixed.yaml"))
        dns = [r for r in p["spec"]["egress"] if any(pt.get("port") == 53 for pt in r.get("ports", []))]
        self.assertEqual(len(dns), 1)
        protos = {pt["protocol"] for pt in dns[0]["ports"] if pt["port"] == 53}
        self.assertEqual(protos, {"UDP", "TCP"})
        sel = dns[0]["to"][0]
        self.assertEqual(sel["podSelector"]["matchLabels"], {"k8s-app": "kube-dns"})
        self.assertEqual(sel["namespaceSelector"]["matchLabels"], {"kubernetes.io/metadata.name": "kube-system"})

    def test_fixed_policy_keeps_the_web_rule(self):
        p = policy_of(load("policy-fixed.yaml"))
        ports = [pt.get("port") for r in p["spec"]["egress"] for pt in r.get("ports", [])]
        self.assertIn(80, ports)

    def test_workloads_have_the_labels_the_policy_uses(self):
        docs = load("workloads.yaml")
        labels = {d["metadata"]["name"]: d["spec"]["template"]["metadata"]["labels"] for d in docs if d["kind"] == "Deployment"}
        self.assertEqual(labels["client"], {"app": "client"})
        self.assertEqual(labels["web"], {"app": "web"})

    def test_everything_lives_in_one_lab_namespace(self):
        for f in ("workloads.yaml", "policy-broken.yaml", "policy-fixed.yaml"):
            for d in load(f):
                if d["kind"] != "Namespace":
                    self.assertEqual(d["metadata"]["namespace"], "cilium-lab", f)


class TestInstall(unittest.TestCase):
    def test_install_refuses_without_a_pinned_chart_version(self):
        env = dict(os.environ, SKIP_RESOURCE_CHECK="1", CILIUM_CHART_VERSION="")
        r = subprocess.run([os.path.join(HERE, "install.sh")], env=env, capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Pin CILIUM_CHART_VERSION", r.stderr)


if __name__ == "__main__":
    unittest.main()
