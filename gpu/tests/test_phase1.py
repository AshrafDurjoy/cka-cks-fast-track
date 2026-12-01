"""Tests for the Phase 1 GPU manifests. Written before the manifests. Status: not run.

Run: python3 -m unittest discover -s gpu/tests -t gpu   (needs PyYAML; skips without it)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

GPU = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.dirname(GPU)


def docs(path):
    with open(path) as f:
        return [d for d in yaml.safe_load_all(f) if d]


@unittest.skipUnless(yaml, "PyYAML not installed")
class TimeSlicing(unittest.TestCase):
    def test_config_shares_each_gpu(self):
        cm = docs(os.path.join(GPU, "scheduling", "time-slicing-config.yaml"))[0]
        self.assertEqual(cm["kind"], "ConfigMap")
        inner = yaml.safe_load(list(cm["data"].values())[0])
        res = inner["sharing"]["timeSlicing"]["resources"][0]
        self.assertEqual(res["name"], "nvidia.com/gpu")
        self.assertGreater(res["replicas"], 1)


@unittest.skipUnless(yaml, "PyYAML not installed")
class Kueue(unittest.TestCase):
    def setUp(self):
        self.o = {}
        for name in ("flavor.yaml", "cluster-queue.yaml", "local-queues.yaml", "job-team-a.yaml"):
            for d in docs(os.path.join(GPU, "kueue", name)):
                key = (d["kind"], d["metadata"]["name"], d["metadata"].get("namespace", ""))
                self.o[key] = d

    def test_cluster_queue_caps_gpus(self):
        cq = self.o[("ClusterQueue", "gpu-shared", "")]
        group = cq["spec"]["resourceGroups"][0]
        self.assertIn("nvidia.com/gpu", group["coveredResources"])
        quotas = {r["name"]: r["nominalQuota"] for r in group["flavors"][0]["resources"]}
        self.assertEqual(quotas["nvidia.com/gpu"], 4)

    def test_each_team_has_a_local_queue(self):
        namespaces = {ns for (kind, name, ns) in self.o if kind == "LocalQueue" and name == "gpu"}
        self.assertEqual(namespaces, {"team-a", "team-b"})
        for (kind, _, _), d in self.o.items():
            if kind == "LocalQueue":
                self.assertEqual(d["spec"]["clusterQueue"], "gpu-shared")

    def test_job_is_queued_and_suspended(self):
        job = self.o[("Job", "train-small", "team-a")]
        self.assertEqual(job["metadata"]["labels"]["kueue.x-k8s.io/queue-name"], "gpu")
        self.assertTrue(job["spec"]["suspend"])
        limits = job["spec"]["template"]["spec"]["containers"][0]["resources"]["limits"]
        self.assertEqual(str(limits["nvidia.com/gpu"]), "1")


@unittest.skipUnless(yaml, "PyYAML not installed")
class ScaleOnQueue(unittest.TestCase):
    def test_scaled_object_uses_queue_depth_not_cpu(self):
        so = docs(os.path.join(REPO, "ai-infra", "vllm-at-scale", "scaledobject.yaml"))[0]
        self.assertEqual(so["kind"], "ScaledObject")
        self.assertEqual(so["spec"]["scaleTargetRef"]["name"], "vllm")
        trig = so["spec"]["triggers"][0]
        self.assertEqual(trig["type"], "prometheus")
        self.assertIn("num_requests_waiting", trig["metadata"]["query"])
        self.assertGreaterEqual(so["spec"]["minReplicaCount"], 1)


@unittest.skipUnless(yaml, "PyYAML not installed")
class Cost(unittest.TestCase):
    def test_cost_rules(self):
        rule = docs(os.path.join(GPU, "cost", "gpu-cost-rules.yaml"))[0]
        rules = [r for g in rule["spec"]["groups"] for r in g["rules"]]
        records = {r["record"] for r in rules if "record" in r}
        self.assertIn("namespace:gpu_requested:sum", records)
        self.assertIn("namespace:gpu_utilisation:avg", records)
        alerts = {r["alert"]: r for r in rules if "alert" in r}
        self.assertIn("GPURequestedButIdle", alerts)
        self.assertTrue(alerts["GPURequestedButIdle"]["annotations"]["runbook"])


if __name__ == "__main__":
    unittest.main()
