"""Tests for the idle GPU finder and cost report. Written before idle.py. Status: not run.

Run: python3 finops/gpu-idle/tests/test_idle.py   (stdlib only)
"""

import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import idle  # noqa: E402

MIN = 60


def series(pod, util, sm, minutes, kind="notebook", team="research", gpus=1, keep=False, step=5):
    labels = {"exported_pod": pod, "exported_namespace": "ml", "pod": "dcgm-exporter-abc",
              "team": team, "kind": kind, "gpus": str(gpus)}
    if keep:
        labels["keep"] = "true"
    return [{"labels": labels, "ts": t * MIN, "util": util, "sm_active": sm} for t in range(0, minutes + 1, step)]


class Labels(unittest.TestCase):
    def test_exported_labels_win_over_exporter_pod(self):
        s = series("nb-1", 0, 0, 5)[0]
        self.assertEqual(idle.workload(s["labels"]), ("ml", "nb-1"))


class Idle(unittest.TestCase):
    def test_idle_for_an_hour_flagged(self):
        r = idle.find_idle(series("nb-1", 0, 0.0, 70), window_s=60 * MIN)
        self.assertEqual([x["pod"] for x in r], ["nb-1"])

    def test_short_idle_not_flagged(self):
        self.assertEqual(idle.find_idle(series("nb-1", 0, 0.0, 30), window_s=60 * MIN), [])

    def test_busy_engine_but_no_sm_work_still_counts_by_sm(self):
        # GPU_UTIL alone is misleading: util high from a tiny kernel loop, SM activity near zero
        r = idle.find_idle(series("nb-2", 60, 0.01, 70), window_s=60 * MIN)
        self.assertEqual(len(r), 1)

    def test_one_busy_sample_resets_idle(self):
        s = series("nb-3", 0, 0.0, 70)
        s[8]["sm_active"] = 0.6  # minute 40 was busy (data load finished, training step)
        self.assertEqual(idle.find_idle(s, window_s=60 * MIN), [])


class Plan(unittest.TestCase):
    def test_actions_by_kind_and_keep(self):
        found = idle.find_idle(
            series("nb-1", 0, 0, 200) + series("train-1", 0, 0, 70, kind="training")
            + series("inf-1", 0, 0, 70, kind="inference") + series("nb-keep", 0, 0, 200, keep=True),
            window_s=60 * MIN)
        acts = {p["pod"]: p["action"] for p in idle.reap_plan(found, grace_s=120 * MIN)}
        self.assertEqual(acts["nb-1"], "scale-to-zero")
        self.assertEqual(acts["train-1"], "page-owner")
        self.assertEqual(acts["inf-1"], "report")
        self.assertEqual(acts["nb-keep"], "skip (keep)")

    def test_notebook_inside_grace_only_warned(self):
        found = idle.find_idle(series("nb-1", 0, 0, 70), window_s=60 * MIN)
        self.assertEqual(idle.reap_plan(found, grace_s=120 * MIN)[0]["action"], "warn")


class Cost(unittest.TestCase):
    def test_allocated_vs_used_per_team(self):
        s = series("a", 0, 0.5, 60, team="t1", gpus=2) + series("b", 0, 0.0, 60, team="t2", gpus=1)
        rep = idle.cost_report(s, rate_per_gpu_hour=3.0)
        self.assertAlmostEqual(rep["t1"]["allocated_gpu_h"], 2.0)
        self.assertAlmostEqual(rep["t1"]["used_gpu_h"], 1.0)
        self.assertAlmostEqual(rep["t1"]["idle_cost"], 3.0)
        self.assertAlmostEqual(rep["t2"]["idle_cost"], 3.0)
        json.dumps(rep)


class Performance(unittest.TestCase):
    def test_100k_samples_under_one_second(self):
        s = []
        for p in range(200):
            s += series(f"p{p}", 0, 0.0 if p % 2 else 0.5, 2495, step=5)[:500]
        t = time.perf_counter()
        idle.find_idle(s, window_s=60 * MIN)
        idle.cost_report(s, 3.0)
        self.assertLess(time.perf_counter() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
