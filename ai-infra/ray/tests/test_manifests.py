"""Tests for the Ray manifests. Written before the manifests. Status: not run.

Run: python3 ai-infra/ray/tests/test_manifests.py   (needs PyYAML; skips without it)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

RAY = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(RAY, name)) as f:
        return {d["kind"]: d for d in yaml.safe_load_all(f) if d}


def images(spec):
    out = [c["image"] for c in spec["headGroupSpec"]["template"]["spec"]["containers"]]
    for g in spec.get("workerGroupSpecs", []):
        out += [c["image"] for c in g["template"]["spec"]["containers"]]
    return out


@unittest.skipUnless(yaml, "PyYAML not installed")
class RayCluster(unittest.TestCase):
    def setUp(self):
        self.rc = load("raycluster.yaml")["RayCluster"]

    def test_namespace_and_api(self):
        self.assertEqual(self.rc["apiVersion"], "ray.io/v1")
        self.assertEqual(self.rc["metadata"]["namespace"], "ai-ray-01")

    def test_pinned_images_same_everywhere(self):
        imgs = images(self.rc["spec"])
        self.assertEqual(len(set(imgs)), 1, "head and workers must run the same Ray image")
        self.assertNotIn(":latest", imgs[0])
        self.assertIn(":", imgs[0])

    def test_two_cpu_workers_no_gpu(self):
        g = self.rc["spec"]["workerGroupSpecs"][0]
        self.assertEqual(g["replicas"], 2)
        limits = g["template"]["spec"]["containers"][0]["resources"]["limits"]
        self.assertNotIn("nvidia.com/gpu", limits)
        self.assertIn("memory", limits)


@unittest.skipUnless(yaml, "PyYAML not installed")
class RayService(unittest.TestCase):
    def setUp(self):
        self.rs = load("rayservice.yaml")["RayService"]

    def test_serve_app_and_autoscaling(self):
        cfg = yaml.safe_load(self.rs["spec"]["serveConfigV2"])
        app = cfg["applications"][0]
        self.assertEqual(app["import_path"], "serve_app:app")
        dep = app["deployments"][0]
        self.assertGreaterEqual(dep["autoscaling_config"]["max_replicas"], 2)
        self.assertEqual(dep["autoscaling_config"]["min_replicas"], 1)

    def test_same_image_as_cluster(self):
        rc = load("raycluster.yaml")["RayCluster"]
        self.assertEqual(set(images(self.rs["spec"]["rayClusterConfig"])), set(images(rc["spec"])))


@unittest.skipUnless(yaml, "PyYAML not installed")
class RayJob(unittest.TestCase):
    def setUp(self):
        self.rj = load("rayjob.yaml")["RayJob"]

    def test_runs_train_job_and_cleans_up(self):
        self.assertIn("train_job.py", self.rj["spec"]["entrypoint"])
        self.assertTrue(self.rj["spec"]["shutdownAfterJobFinishes"])
        self.assertGreater(self.rj["spec"]["ttlSecondsAfterFinished"], 0)

    def test_two_cpu_workers_same_image(self):
        spec = self.rj["spec"]["rayClusterSpec"]
        self.assertEqual(spec["workerGroupSpecs"][0]["replicas"], 2)
        rc = load("raycluster.yaml")["RayCluster"]
        self.assertEqual(set(images(spec)), set(images(rc["spec"])))


if __name__ == "__main__":
    unittest.main()
