"""YAML tests for the Multus lab and the DRA claim. Written before the manifests. Status: not run.

Run: python3 gpu/networking/tests/test_manifests.py   (skips without PyYAML)
"""

import json
import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(rel):
    with open(os.path.join(HERE, rel)) as f:
        return list(yaml.safe_load_all(f))


@unittest.skipUnless(yaml, "PyYAML not installed")
class Manifests(unittest.TestCase):
    def test_nad_config_is_valid_json_bridge(self):
        (nad,) = load("multus/nad.yaml")
        cfg = json.loads(nad["spec"]["config"])
        self.assertEqual((cfg["type"], cfg["name"]), ("bridge", nad["metadata"]["name"]))
        self.assertEqual(cfg["ipam"]["type"], "host-local")

    def test_pods_attach_the_network_in_their_own_namespace(self):
        (nad,) = load("multus/nad.yaml")
        for pod in load("multus/pods.yaml"):
            self.assertEqual(pod["metadata"]["namespace"], "gpu-networking")
            self.assertEqual(pod["metadata"]["annotations"]["k8s.v1.cni.cncf.io/networks"], nad["metadata"]["name"])
            image = pod["spec"]["containers"][0]["image"]
            self.assertNotIn(":latest", image)
            self.assertIn(":", image)

    def test_claim_pairs_gpu_and_nic_on_one_pcie_root(self):
        tmpl = load("claim-gpu-nic.yaml")[0]
        reqs = [r["name"] for r in tmpl["spec"]["spec"]["devices"]["requests"]]
        cons = tmpl["spec"]["spec"]["devices"]["constraints"][0]
        self.assertEqual(sorted(cons["requests"]), sorted(reqs))
        self.assertIn("pcieRoot", cons["matchAttribute"])


if __name__ == "__main__":
    unittest.main()
