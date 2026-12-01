"""Tests for the GPU session 1 manifests. Written before the manifests. Status: not run.

Run: python3 -m unittest discover -s gpu/tests -t gpu   (needs PyYAML; skips without it)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "session-1")


def objects():
    with open(os.path.join(DIR, "vllm.yaml")) as f:
        return {(d["kind"], d["metadata"]["name"]): d for d in yaml.safe_load_all(f) if d}


@unittest.skipUnless(yaml, "PyYAML not installed")
class Vllm(unittest.TestCase):
    def setUp(self):
        self.o = objects()
        self.pod = self.o[("Deployment", "vllm")]["spec"]["template"]["spec"]
        self.c = self.pod["containers"][0]

    def test_requests_exactly_one_gpu(self):
        self.assertEqual(str(self.c["resources"]["limits"]["nvidia.com/gpu"]), "1")

    def test_lands_only_on_gpu_nodes(self):
        self.assertEqual(self.pod["nodeSelector"]["accelerator"], "gpu")
        keys = [t["key"] for t in self.pod["tolerations"]]
        self.assertIn("nvidia.com/gpu", keys)

    def test_image_is_pinned(self):
        self.assertRegex(self.c["image"], r"^vllm/vllm-openai:v\d+\.\d+\.\d+$")

    def test_bounded_context_and_memory_use(self):
        args = self.c["args"]
        self.assertIn("--max-model-len", args)
        self.assertIn("--gpu-memory-utilization", args)

    def test_shared_memory_volume(self):
        mounts = {m["name"]: m["mountPath"] for m in self.c["volumeMounts"]}
        self.assertEqual(mounts["dshm"], "/dev/shm")
        vols = {v["name"]: v for v in self.pod["volumes"]}
        self.assertEqual(vols["dshm"]["emptyDir"]["medium"], "Memory")

    def test_health_probes(self):
        self.assertEqual(self.c["readinessProbe"]["httpGet"]["path"], "/health")
        self.assertIn("startupProbe", self.c)

    def test_service_exposes_openai_port(self):
        svc = self.o[("Service", "vllm")]
        self.assertEqual(svc["spec"]["ports"][0]["targetPort"], "http")


if __name__ == "__main__":
    unittest.main()
