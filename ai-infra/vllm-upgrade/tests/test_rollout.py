"""Tests for the rollout manifests and the CPU demo server and probe. Written before them. Status: not run.

Run: python3 ai-infra/vllm-upgrade/tests/test_rollout.py   (YAML tests skip without PyYAML)
"""

import os
import subprocess
import sys
import time
import unittest
import urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEMO = os.path.join(HERE, "cpu-demo")
sys.path.insert(0, DEMO)
import probe  # noqa: E402

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


def load(path):
    with open(path) as f:
        return {(d["kind"], d["metadata"]["name"]): d for d in yaml.safe_load_all(f)}


@unittest.skipUnless(yaml, "PyYAML not installed")
class Manifests(unittest.TestCase):
    def test_gpu_rollout_steps_match_gate(self):
        d = load(os.path.join(HERE, "rollout.yaml"))
        steps = d[("Rollout", "vllm")]["spec"]["strategy"]["canary"]["steps"]
        weights = [s["setWeight"] for s in steps if "setWeight" in s]
        self.assertEqual(weights, [5, 25, 50, 100])
        self.assertEqual(sum("analysis" in s for s in steps), 3)
        conds = [m["successCondition"] for m in d[("AnalysisTemplate", "vllm-canary")]["spec"]["metrics"]]
        self.assertIn("result[0] <= 1.10", conds)
        self.assertIn("result[0] < 0.01", conds)

    def test_demo_uses_canary_service_and_job_probe(self):
        d = load(os.path.join(DEMO, "rollout.yaml"))
        canary = d[("Rollout", "vllm-demo")]["spec"]["strategy"]["canary"]
        self.assertEqual((canary["canaryService"], canary["stableService"]), ("vllm-demo-canary", "vllm-demo-stable"))
        job = d[("AnalysisTemplate", "canary-probe")]["spec"]["metrics"][0]["provider"]["job"]
        env = {e["name"]: e["value"] for e in job["spec"]["template"]["spec"]["containers"][0]["env"]}
        self.assertEqual(env["URL"], "http://vllm-demo-canary:8000")

    def test_images_pinned(self):
        for path in (os.path.join(HERE, "rollout.yaml"), os.path.join(DEMO, "rollout.yaml")):
            with open(path) as f:
                text = f.read()
            self.assertNotIn(":latest", text)


class DemoServerAndProbe(unittest.TestCase):
    def start(self, delay_ms, port):
        env = dict(os.environ, BIND="127.0.0.1", PORT=str(port), DELAY_MS=str(delay_ms), VERSION="v2")
        p = subprocess.Popen([sys.executable, os.path.join(DEMO, "server.py")], env=env)
        self.addCleanup(p.terminate)
        for _ in range(100):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=1).close()
                return
            except OSError:
                time.sleep(0.1)
        self.fail(f"demo server on {port} did not start")

    def test_fast_canary_passes_and_slow_canary_fails(self):
        self.start(10, 18611)
        self.start(400, 18612)
        res, ok = probe.run("http://127.0.0.1:18611", 20, 300)
        self.assertTrue(ok, res)
        res, ok = probe.run("http://127.0.0.1:18612", 10, 300)
        self.assertFalse(ok, res)

    def test_unreachable_counts_as_failure(self):
        res, ok = probe.run("http://127.0.0.1:9", 3, 300)
        self.assertEqual(res["errors"], 3)
        self.assertFalse(ok)

    def test_p95(self):
        self.assertEqual(probe.p95(list(range(1, 101))), 95)


if __name__ == "__main__":
    unittest.main()
