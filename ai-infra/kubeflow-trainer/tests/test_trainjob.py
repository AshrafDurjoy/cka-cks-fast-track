"""Tests for check_trainjob.py and the lab manifests. Written before them. Status: not run.

Run: python3 ai-infra/kubeflow-trainer/tests/test_trainjob.py   (YAML tests skip without PyYAML)
"""

import copy
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import check_trainjob as c  # noqa: E402

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

TJ = {"metadata": {"labels": {}}, "spec": {"initializer": {"dataset": {"storageUri": "x"}}, "trainer": {
    "numNodes": 2, "resourcesPerNode": {"requests": {"cpu": "1", "memory": "2Gi"}, "limits": {"memory": "2Gi"}}}}}
Q = {"spec": {"hard": {"requests.cpu": "2", "requests.memory": "5Gi"}}}


class Check(unittest.TestCase):
    def test_deadlock_risk_without_gang(self):
        f = c.check(TJ, Q)
        self.assertTrue(any(x.startswith("deadlock risk") for x in f), f)

    def test_gang_admission_turns_it_into_a_note(self):
        tj = copy.deepcopy(TJ)
        tj["metadata"]["labels"]["kueue.x-k8s.io/queue-name"] = "trainer"
        f = c.check(tj, Q)
        self.assertEqual(c.errors(f), [])
        self.assertTrue(f[0].startswith("note:"))

    def test_room_for_initializer_is_ok(self):
        self.assertEqual(c.check(TJ, {"spec": {"hard": {"requests.cpu": "4", "requests.memory": "8Gi"}}}), [])

    def test_workers_alone_too_big(self):
        tj = copy.deepcopy(TJ)
        tj["spec"]["trainer"]["numNodes"] = 4
        self.assertIn("workers alone need 4 CPU", c.check(tj, Q)[0])

    def test_missing_resources(self):
        tj = copy.deepcopy(TJ)
        tj["spec"]["trainer"]["resourcesPerNode"] = {}
        f = c.check(tj, Q)
        self.assertTrue(any("requests cpu and memory" in x for x in f))

    def test_units(self):
        self.assertEqual(c.cpu("500m"), 0.5)
        self.assertEqual(c.mem("512Mi"), 512 * 2**20)


@unittest.skipUnless(yaml, "PyYAML not installed")
class Manifests(unittest.TestCase):
    def test_lab_files_show_the_deadlock_shape_but_use_kueue(self):
        with open(os.path.join(HERE, "trainjob.yaml")) as f:
            tj = yaml.safe_load(f)
        with open(os.path.join(HERE, "quota.yaml")) as f:
            q = [d for d in yaml.safe_load_all(f) if d["kind"] == "ResourceQuota"][0]
        self.assertEqual(tj["spec"]["runtimeRef"]["name"], "torch-distributed")
        f = c.check(tj, q)
        self.assertEqual(c.errors(f), [])  # gang label present: a note, not an error
        tj["metadata"]["labels"].pop("kueue.x-k8s.io/queue-name")
        self.assertTrue(any(x.startswith("deadlock risk") for x in c.check(tj, q)))


class Performance(unittest.TestCase):
    def test_10k_checks_under_one_second(self):
        t = time.perf_counter()
        for i in range(10_000):
            tj = {"metadata": {"labels": {}}, "spec": {"initializer": {}, "trainer": {
                "numNodes": 1 + i % 8, "resourcesPerNode": {"requests": {"cpu": "1", "memory": "1Gi"}, "limits": {"memory": "1Gi"}}}}}
            c.check(tj, Q)
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
