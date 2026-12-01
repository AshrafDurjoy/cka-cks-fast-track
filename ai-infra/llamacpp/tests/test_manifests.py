"""Tests for the llama.cpp serving manifests. Written before the manifests. Status: not run.

Run: python3 -m unittest discover -s ai-infra/llamacpp/tests -t ai-infra/llamacpp   (needs PyYAML)
"""

import glob
import os
import re
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def objects():
    out = {}
    for path in glob.glob(os.path.join(DIR, "*.yaml")):
        if path.endswith("kustomization.yaml"):
            continue
        with open(path) as f:
            for d in yaml.safe_load_all(f):
                if d:
                    out[(d["kind"], d["metadata"]["name"])] = d
    return out


@unittest.skipUnless(yaml, "PyYAML not installed")
class LlamaCpp(unittest.TestCase):
    def setUp(self):
        self.o = objects()
        self.dep = self.o[("Deployment", "llama")]
        self.c = self.dep["spec"]["template"]["spec"]["containers"][0]

    def test_everything_is_in_namespace_llm(self):
        for (kind, name), d in self.o.items():
            if kind != "Namespace":
                self.assertEqual(d["metadata"].get("namespace"), "llm", f"{kind}/{name}")

    def test_image_is_pinned(self):
        self.assertRegex(self.c["image"], r":server-b\d+$")

    def test_server_args(self):
        args = " ".join(self.c["args"])
        for flag in ("-m /models/model.gguf", "--host 0.0.0.0", "--port 8080", "--metrics"):
            self.assertIn(flag, args)
        self.assertRegex(args, r"(-c|--ctx-size) \d+")
        self.assertRegex(args, r"(-np|--parallel) \d+")

    def test_probes_and_resources(self):
        self.assertEqual(self.c["readinessProbe"]["httpGet"]["path"], "/health")
        self.assertIn("startupProbe", self.c)
        self.assertIn("memory", self.c["resources"]["limits"])
        self.assertIn("cpu", self.c["resources"]["requests"])

    def test_weights_mounted_read_only_from_pvc(self):
        mounts = {m["name"]: m for m in self.c["volumeMounts"]}
        self.assertTrue(mounts["models"]["readOnly"])
        vols = {v["name"]: v for v in self.dep["spec"]["template"]["spec"]["volumes"]}
        self.assertEqual(vols["models"]["persistentVolumeClaim"]["claimName"], "models")

    def test_download_job_writes_to_same_pvc_and_needs_a_url(self):
        job = self.o[("Job", "download-model")]
        spec = job["spec"]["template"]["spec"]
        vols = {v["name"]: v for v in spec["volumes"]}
        self.assertEqual(vols["models"]["persistentVolumeClaim"]["claimName"], "models")
        env = spec["containers"][0]["env"]
        self.assertTrue(any(e["name"] == "MODEL_URL" for e in env))

    def test_hpa_targets_the_deployment(self):
        hpa = self.o[("HorizontalPodAutoscaler", "llama")]
        self.assertEqual(hpa["spec"]["scaleTargetRef"]["name"], "llama")
        self.assertGreaterEqual(hpa["spec"]["maxReplicas"], hpa["spec"]["minReplicas"])

    def test_gpu_ready_overlay_requests_a_gpu(self):
        with open(os.path.join(DIR, "gpu", "patch-gpu.yaml")) as f:
            text = f.read()
        self.assertIn("nvidia.com/gpu", text)
        self.assertTrue(re.search(r"tolerations", text))


if __name__ == "__main__":
    unittest.main()
