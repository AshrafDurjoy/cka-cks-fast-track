"""YAML tests for the KServe manifests. Written before them. Status: not run.

Run: python3 ai-infra/kserve/tests/test_manifests.py   (skips without PyYAML)
"""

import os
import unittest

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    with open(os.path.join(HERE, name)) as f:
        (doc,) = list(yaml.safe_load_all(f))
    return doc


@unittest.skipUnless(yaml, "PyYAML not installed")
class Manifests(unittest.TestCase):
    def test_all_in_lab_namespace(self):
        for n in ("isvc-raw-keda.yaml", "isvc-serverless.yaml", "llmisvc.yaml"):
            self.assertEqual(load(n)["metadata"]["namespace"], "kserve-lab", n)

    def test_raw_mode_uses_keda_and_keeps_one_replica(self):
        d = load("isvc-raw-keda.yaml")
        ann = d["metadata"]["annotations"]
        self.assertEqual(ann["serving.kserve.io/deploymentMode"], "RawDeployment")
        self.assertEqual(ann["serving.kserve.io/autoscalerClass"], "keda")
        # RawDeployment cannot scale from zero on HTTP requests (KServe docs snippet), so min is 1
        self.assertGreaterEqual(d["spec"]["predictor"]["minReplicas"], 1)

    def test_serverless_scales_to_zero_with_canary(self):
        p = load("isvc-serverless.yaml")["spec"]["predictor"]
        self.assertEqual(p["minReplicas"], 0)
        self.assertTrue(0 < p["canaryTrafficPercent"] < 100)

    def test_llm_service_has_keda_trigger_on_queue(self):
        d = load("llmisvc.yaml")
        trig = d["spec"]["scaling"]["keda"]["triggers"][0]
        self.assertEqual(trig["type"], "prometheus")
        self.assertIn("num_requests_waiting", trig["metadata"]["query"])

    def test_resources_set_everywhere(self):
        for n in ("isvc-raw-keda.yaml", "isvc-serverless.yaml"):
            res = load(n)["spec"]["predictor"]["model"]["resources"]
            self.assertIn("memory", res["limits"], n)


if __name__ == "__main__":
    unittest.main()
