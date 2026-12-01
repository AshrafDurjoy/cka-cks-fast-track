"""Tests for replay.py and metrics.py. Written before them. Status: not run.

Run: python3 gpu/scheduler-bakeoff/tests/test_replay.py   (stdlib only)
"""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import metrics  # noqa: E402
import replay  # noqa: E402

GANG = {"id": "j1", "arrive": 5.0, "gpus": 32, "duration": 3600.0, "kind": "train", "priority": 1, "team": "research"}
ONE = {"id": "j2", "arrive": 9.0, "gpus": 1, "duration": 600.0, "kind": "infer", "priority": 3, "team": "search"}


class Replay(unittest.TestCase):
    def test_gang_becomes_four_8_gpu_pods(self):
        (j,) = [d for d in replay.job(GANG, "kueue") if d["kind"] == "Job"]
        self.assertEqual(j["spec"]["parallelism"], 4)
        req = j["spec"]["template"]["spec"]["containers"][0]["resources"]["requests"]
        self.assertEqual(req["nvidia.com/gpu"], "8")
        self.assertEqual(j["metadata"]["labels"]["kueue.x-k8s.io/queue-name"], "bakeoff")

    def test_every_arm_targets_kwok_nodes(self):
        for arm in ("kueue", "volcano", "kai"):
            j = [d for d in replay.job(ONE, arm) if d["kind"] == "Job"][0]
            spec = j["spec"]["template"]["spec"]
            self.assertEqual(spec["nodeSelector"], {"type": "kwok"})
            self.assertEqual(spec["tolerations"][0]["key"], "kwok.x-k8s.io/node")

    def test_volcano_gets_a_podgroup_with_min_member(self):
        docs = replay.job(GANG, "volcano")
        pg = [d for d in docs if d["kind"] == "PodGroup"][0]
        self.assertEqual(pg["spec"]["minMember"], 4)
        j = [d for d in docs if d["kind"] == "Job"][0]
        self.assertEqual(j["spec"]["template"]["spec"]["schedulerName"], "volcano")

    def test_kai_scheduler_name_and_queue(self):
        j = [d for d in replay.job(ONE, "kai") if d["kind"] == "Job"][0]
        self.assertEqual(j["spec"]["template"]["spec"]["schedulerName"], "kai-scheduler")

    def test_order_and_speedup(self):
        docs = replay.replay([ONE, GANG], "kueue", speedup=60)
        names = [d["metadata"]["name"] for d in docs if d["kind"] == "Job"]
        self.assertEqual(names, ["train-j1", "infer-j2"])
        ann = docs[0]["spec"]["template"]["metadata"]["annotations"]
        self.assertEqual(ann["kwok.x-k8s.io/complete-after"], "60s")

    def test_unknown_arm(self):
        with self.assertRaises(ValueError):
            replay.job(ONE, "yunikorn")


def pod(job, created, scheduled=None):
    conds = [{"type": "PodScheduled", "status": "True", "lastTransitionTime": scheduled}] if scheduled else \
            [{"type": "PodScheduled", "status": "False", "lastTransitionTime": created}]
    return {"metadata": {"labels": {"bakeoff/job": job}, "creationTimestamp": created}, "status": {"conditions": conds}}


class Metrics(unittest.TestCase):
    def test_wait_is_first_pod_scheduled(self):
        pj = {"items": [pod("a", "2026-12-01T10:00:00Z", "2026-12-01T10:00:30Z"),
                        pod("a", "2026-12-01T10:00:00Z", "2026-12-01T10:00:10Z"),
                        pod("b", "2026-12-01T10:00:00Z", "2026-12-01T10:02:00Z")]}
        self.assertEqual(metrics.waits(pj), {"a": 10.0, "b": 120.0})

    def test_summary_counts_never_scheduled(self):
        pj = {"items": [pod("a", "2026-12-01T10:00:00Z", "2026-12-01T10:00:10Z"), pod("c", "2026-12-01T10:00:00Z")]}
        s = metrics.summary(pj, "kueue")
        self.assertEqual((s["jobs"], s["scheduled"], s["never_scheduled"]), (2, 1, 1))


if __name__ == "__main__":
    unittest.main()
