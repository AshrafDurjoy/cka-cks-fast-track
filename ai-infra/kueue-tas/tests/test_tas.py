"""Tests for placement.py and the TAS manifests. Written before both. Status: not run.

Run: python3 ai-infra/kueue-tas/tests/test_tas.py   (YAML tests skip without PyYAML)
"""

import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import placement as pl  # noqa: E402

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

B, R = "lab.example.com/topology-block", "lab.example.com/topology-rack"
NODES = {"w1": {B: "b1", R: "r1"}, "w2": {B: "b1", R: "r2"}, "w3": {B: "b2", R: "r3"}, "w4": {B: "b2", R: "r4"}}


def pods(*nodes):
    return [{"name": f"p{i}", "node": n} for i, n in enumerate(nodes)]


class Placement(unittest.TestCase):
    def test_required_rack_met(self):
        self.assertEqual(pl.check(pods("w1", "w1", "w1"), NODES, required=R), [])

    def test_required_rack_broken(self):
        f = pl.check(pods("w1", "w2", "w1"), NODES, required=R)
        self.assertEqual(len(pl.errors(f)), 1)
        self.assertIn("got 2", f[0])

    def test_preferred_spread_is_a_note_not_an_error(self):
        f = pl.check(pods("w1", "w2", "w3", "w4"), NODES, preferred=B)
        self.assertEqual(pl.errors(f), [])
        self.assertTrue(f[0].startswith("note:"))

    def test_unscheduled_pods_reported(self):
        self.assertIn("not scheduled", pl.check(pods("w1", None), NODES, required=R)[0])


@unittest.skipUnless(yaml, "PyYAML not installed")
class Manifests(unittest.TestCase):
    def load(self, name):
        with open(os.path.join(HERE, name)) as f:
            return [d for d in yaml.safe_load_all(f) if d]

    def test_flavor_points_at_topology_and_levels_match_kind_labels(self):
        docs = {d["kind"]: d for d in self.load("topology.yaml")}
        self.assertEqual(docs["ResourceFlavor"]["spec"]["topologyName"], docs["Topology"]["metadata"]["name"])
        levels = [lv["nodeLabel"] for lv in docs["Topology"]["spec"]["levels"]]
        self.assertEqual(levels[:2], [B, R])
        (kind_cfg,) = self.load("kind-config.yaml")
        workers = [n for n in kind_cfg["nodes"] if n["role"] == "worker"]
        for w in workers:
            self.assertTrue({B, R} <= set(w["labels"]))
            self.assertEqual(w["labels"]["lab.example.com/tas-node"], "true")

    def test_every_cq_flavor_is_tas(self):
        docs = {d["kind"]: d for d in self.load("topology.yaml")}
        for rg in docs["ClusterQueue"]["spec"]["resourceGroups"]:
            for fl in rg["flavors"]:
                self.assertEqual(fl["name"], docs["ResourceFlavor"]["metadata"]["name"])

    def test_job_annotations_name_defined_levels(self):
        docs = {d["kind"]: d for d in self.load("topology.yaml")}
        levels = {lv["nodeLabel"] for lv in docs["Topology"]["spec"]["levels"]}
        for job in self.load("jobs.yaml"):
            ann = job["spec"]["template"]["metadata"]["annotations"]
            (value,) = ann.values()
            self.assertIn(value, levels, job["metadata"]["name"])
            self.assertTrue(job["spec"]["suspend"])
            self.assertEqual(job["metadata"]["labels"]["kueue.x-k8s.io/queue-name"], "tas")


class Performance(unittest.TestCase):
    def test_10k_pod_jobs_checked_fast(self):
        big = [{"name": f"p{i}", "node": f"w{i % 4 + 1}"} for i in range(10_000)]
        t = time.perf_counter()
        for _ in range(20):
            pl.check(big, NODES, required=R, preferred=B)
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
