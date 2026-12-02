"""Unit tests for the DRA manifests. Written before the manifests. Status: not run.
Shapes follow the resource.k8s.io/v1 example seen in the sweep (dranet docs snippet, cycle 12).

Run: python3 gpu/dra/tests/test_manifests.py   (needs PyYAML; skips without it)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

DRA = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(DRA, name)) as f:
        return [d for d in yaml.safe_load_all(f) if d]


@unittest.skipUnless(yaml, "PyYAML not installed")
class DeviceClassTests(unittest.TestCase):
    def test_class_selects_driver_with_cel(self):
        dc = load("deviceclass.yaml")[0]
        self.assertEqual(dc["apiVersion"], "resource.k8s.io/v1")
        self.assertEqual(dc["kind"], "DeviceClass")
        self.assertIn("device.driver ==", dc["spec"]["selectors"][0]["cel"]["expression"])


@unittest.skipUnless(yaml, "PyYAML not installed")
class ClaimTemplateTests(unittest.TestCase):
    def setUp(self):
        self.objs = {d["kind"]: d for d in load("whole-gpu.yaml")}

    def test_template_requests_exactly_one_device_of_the_class(self):
        req = self.objs["ResourceClaimTemplate"]["spec"]["spec"]["devices"]["requests"][0]
        self.assertEqual(req["exactly"]["deviceClassName"], "gpu.example.com")
        self.assertEqual(req["exactly"].get("count", 1), 1)

    def test_selector_filters_by_memory(self):
        req = self.objs["ResourceClaimTemplate"]["spec"]["spec"]["devices"]["requests"][0]
        expr = req["exactly"]["selectors"][0]["cel"]["expression"]
        self.assertIn("capacity", expr)

    def test_pod_uses_the_template_and_container_references_it(self):
        pod = self.objs["Pod"]
        claim = pod["spec"]["resourceClaims"][0]
        self.assertEqual(claim["resourceClaimTemplateName"], self.objs["ResourceClaimTemplate"]["metadata"]["name"])
        used = pod["spec"]["containers"][0]["resources"]["claims"][0]["name"]
        self.assertEqual(used, claim["name"])
        self.assertNotIn("nvidia.com/gpu", str(pod["spec"]["containers"][0]["resources"]))


@unittest.skipUnless(yaml, "PyYAML not installed")
class SharedClaimTests(unittest.TestCase):
    def test_two_containers_share_one_named_claim(self):
        objs = load("shared-gpu.yaml")
        claim = [o for o in objs if o["kind"] == "ResourceClaim"][0]
        pod = [o for o in objs if o["kind"] == "Pod"][0]
        self.assertEqual(pod["spec"]["resourceClaims"][0]["resourceClaimName"], claim["metadata"]["name"])
        names = {c["resources"]["claims"][0]["name"] for c in pod["spec"]["containers"]}
        self.assertEqual(len(pod["spec"]["containers"]), 2)
        self.assertEqual(names, {pod["spec"]["resourceClaims"][0]["name"]})


if __name__ == "__main__":
    unittest.main()
