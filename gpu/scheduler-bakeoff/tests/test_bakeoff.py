"""Tests for the bake-off trace, simulator and kwok node writer. Written before them. Status: not run.

Run: python3 gpu/scheduler-bakeoff/tests/test_bakeoff.py   (kwok YAML test skips without PyYAML)
"""

import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import kwok_nodes  # noqa: E402
import sim  # noqa: E402
import trace  # noqa: E402

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None


class Trace(unittest.TestCase):
    def test_seeded_and_shaped(self):
        a, b = trace.make(200, seed=4), trace.make(200, seed=4)
        self.assertEqual(a, b)
        self.assertTrue(all(j["gpus"] % 8 == 0 for j in a if j["kind"] == "train"))
        self.assertTrue(all(j["gpus"] == 1 for j in a if j["kind"] == "infer"))
        self.assertEqual([j["arrive"] for j in a], sorted(j["arrive"] for j in a))


class Sim(unittest.TestCase):
    def test_head_of_line_blocking_under_fifo(self):
        # a 64-GPU job arrives while 1 node is busy; 1-GPU jobs behind it must wait under fifo
        tr = [{"id": "busy", "arrive": 0, "gpus": 8, "duration": 1000, "kind": "train", "priority": 1, "team": "a"},
              {"id": "big", "arrive": 1, "gpus": 64, "duration": 100, "kind": "train", "priority": 1, "team": "a"},
              {"id": "small", "arrive": 2, "gpus": 1, "duration": 10, "kind": "infer", "priority": 3, "team": "b"}]
        fifo = sim.simulate(tr, nodes=8, policy="fifo")
        back = sim.simulate(tr, nodes=8, policy="backfill")
        self.assertEqual(fifo["jobs_run"], 3)
        self.assertGreater(fifo["wait_p95_s"], back["wait_p95_s"] - 1e-9)

    def test_backfill_uses_more_and_waits_less_on_a_busy_trace(self):
        tr = trace.make(400, seed=2, mean_gap_s=30)
        f, b = sim.simulate(tr, 8, "fifo"), sim.simulate(tr, 8, "backfill")
        self.assertEqual(f["jobs_run"], b["jobs_run"])
        self.assertLessEqual(b["wait_p50_s"], f["wait_p50_s"])
        self.assertGreaterEqual(b["utilisation"], f["utilisation"])

    def test_backfill_can_starve_big_gangs(self):
        # one long 1-GPU job holds node 0, a 64-GPU gang arrives, then overlapping 1-GPU jobs keep coming:
        # under backfill node 0 is never empty, so the gang waits for the whole stream; fifo runs it at t=100
        tr = [{"id": "s0", "arrive": 0, "gpus": 1, "duration": 100, "kind": "infer", "priority": 3, "team": "a"},
              {"id": "gang", "arrive": 1, "gpus": 64, "duration": 50, "kind": "train", "priority": 1, "team": "a"}]
        tr += [{"id": f"s{i}", "arrive": 2 + 50 * i, "gpus": 1, "duration": 100, "kind": "infer", "priority": 3,
                "team": "b"} for i in range(1, 40)]
        f, b = sim.simulate(tr, 8, "fifo"), sim.simulate(tr, 8, "backfill")
        self.assertLess(f["big_job_max_wait_s"], 200)
        self.assertGreater(b["big_job_max_wait_s"], 1500)

    def test_job_bigger_than_the_fleet_is_dropped_not_stuck(self):
        tr = [{"id": "huge", "arrive": 0, "gpus": 1024, "duration": 1, "kind": "train", "priority": 1, "team": "a"},
              {"id": "ok", "arrive": 1, "gpus": 1, "duration": 1, "kind": "infer", "priority": 3, "team": "a"}]
        self.assertEqual(sim.simulate(tr, 2, "fifo")["jobs_run"], 1)


@unittest.skipUnless(yaml, "PyYAML not installed")
class Kwok(unittest.TestCase):
    def test_fake_gpu_nodes(self):
        docs = list(yaml.safe_load_all(kwok_nodes.nodes_yaml(8, per_rack=4)))
        self.assertEqual(len(docs), 8)
        self.assertEqual(docs[0]["status"]["capacity"]["nvidia.com/gpu"], "8")
        self.assertEqual({d["metadata"]["labels"]["lab.example.com/topology-rack"] for d in docs}, {"r0", "r1"})
        self.assertEqual(docs[0]["spec"]["taints"][0]["effect"], "NoSchedule")


class Performance(unittest.TestCase):
    def test_1k_jobs_both_policies_under_one_second(self):
        tr = trace.make(1000, seed=3, mean_gap_s=40)
        t = time.perf_counter()
        sim.simulate(tr, 32, "fifo")
        sim.simulate(tr, 32, "backfill")
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
