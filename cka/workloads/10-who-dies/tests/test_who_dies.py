"""Tests for who_dies.py: predict which pod the scheduler preempts, which one the kubelet evicts under memory pressure, and which one the Linux
OOM killer picks. Written before the code. Status: run on the work Mac with made-up nodes and pods; never compared with a real node.

Sources (search snippets, pages not opened, so not checked): three different components can decide which container dies (scheduler preemption
at admission, kubelet node-pressure eviction at run time, the Linux OOM killer with no Kubernetes semantics) (dev.to); kubelet eviction ranks
pods first by whether their usage exceeds requests, then by priority, then by usage relative to requests (oneuptime); the scheduler preempts
lower-priority pods and tries, best effort, to avoid breaking PodDisruptionBudgets (oneuptime); preemptionPolicy: Never and the reserved
system-node-critical range exist (sailor.sh).
From memory, not checked: oom_score_adj is -997 for Guaranteed and critical pods, 1000 for BestEffort, and for Burstable
min(max(2, 1000 - 1000 * memory_request / node_memory), 999).

Run: python3 cka/workloads/10-who-dies/tests/test_who_dies.py   (stdlib only)
"""

import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import who_dies as wd  # noqa: E402

GI = 1024 ** 3
MI = 1024 ** 2
NODE = {"cpu": 8.0, "memory": 32 * GI}


def pod(name, prio=0, req=None, lim=None, use=None, pdb=False, policy="PreemptLowerPriority"):
    return {"name": name, "priority": prio, "requests": req or {}, "limits": lim or {}, "usage": use or {}, "pdb_protected": pdb,
            "preemption_policy": policy}


def R(cpu, mem):
    return {"cpu": cpu, "memory": mem}


class TestQosAndOom(unittest.TestCase):
    def test_qos(self):
        self.assertEqual(wd.qos(R(1, GI), R(1, GI)), "Guaranteed")
        self.assertEqual(wd.qos(R(1, GI), R(2, 2 * GI)), "Burstable")
        self.assertEqual(wd.qos({}, {}), "BestEffort")

    def test_oom_score_adj_by_class(self):
        self.assertEqual(wd.oom_score_adj(pod("g", req=R(1, GI), lim=R(1, GI)), 32 * GI), -997)
        self.assertEqual(wd.oom_score_adj(pod("b"), 32 * GI), 1000)

    def test_burstable_score_falls_as_the_request_grows(self):
        small = wd.oom_score_adj(pod("s", req=R(0.1, 128 * MI), lim=R(1, 4 * GI)), 32 * GI)
        big = wd.oom_score_adj(pod("l", req=R(1, 16 * GI), lim=R(2, 20 * GI)), 32 * GI)
        self.assertGreater(small, big)
        # integer division as in the kubelet formula: 1000 - (1000 * 128Mi) // 32Gi = 1000 - 3 = 997 (the first draft said 996, rounding wrongly)
        self.assertEqual(small, 997)
        self.assertEqual(big, 500)

    def test_burstable_score_is_clamped(self):
        self.assertEqual(wd.oom_score_adj(pod("x", req=R(1, 32 * GI), lim=R(2, 33 * GI)), 32 * GI), 2)
        self.assertEqual(wd.oom_score_adj(pod("y", req=R(1, 1), lim=R(2, GI)), 32 * GI), 999)

    def test_critical_priority_gets_the_protected_score(self):
        self.assertEqual(wd.oom_score_adj(pod("c", prio=2000001000, req=R(0.1, 64 * MI), lim=R(1, GI)), 32 * GI), -997)


class TestOomKillOrder(unittest.TestCase):
    def test_highest_score_dies_first_and_priority_is_ignored(self):
        pods = [pod("important-small-request", prio=1000000, req=R(0.1, 128 * MI), lim=R(1, 4 * GI)),
                pod("batch-large-request", prio=0, req=R(1, 16 * GI), lim=R(2, 20 * GI)),
                pod("payments", prio=500000, req=R(1, 4 * GI), lim=R(1, 4 * GI))]
        order = [p["name"] for p in wd.oom_order(pods, NODE)]
        self.assertEqual(order, ["important-small-request", "batch-large-request", "payments"])


class TestEvictionOrder(unittest.TestCase):
    def test_exceeding_requests_comes_first_then_priority_then_overshoot(self):
        pods = [pod("a-within", prio=0, req=R(1, 4 * GI), use={"memory": 2 * GI}),
                pod("b-over-low", prio=0, req=R(1, 1 * GI), use={"memory": 3 * GI}),
                pod("c-over-high", prio=1000, req=R(1, 1 * GI), use={"memory": 3 * GI}),
                pod("d-over-low-bigger", prio=0, req=R(1, 1 * GI), use={"memory": 6 * GI})]
        order = [p["name"] for p in wd.eviction_order(pods)]
        self.assertEqual(order, ["d-over-low-bigger", "b-over-low", "c-over-high", "a-within"])

    def test_pod_without_a_request_always_exceeds_it(self):
        pods = [pod("none", use={"memory": 100 * MI}), pod("within", req=R(1, GI), use={"memory": 100 * MI})]
        self.assertEqual([p["name"] for p in wd.eviction_order(pods)], ["none", "within"])

    def test_pods_not_using_memory_are_last(self):
        pods = [pod("idle", req=R(1, GI), use={"memory": 0}), pod("busy", req=R(1, GI), use={"memory": 2 * GI})]
        self.assertEqual(wd.eviction_order(pods)[0]["name"], "busy")


class TestPreemption(unittest.TestCase):
    def full_node(self):
        return [pod("batch-1", prio=0, req=R(2, 8 * GI)), pod("batch-2", prio=0, req=R(2, 8 * GI)),
                pod("web", prio=1000, req=R(2, 8 * GI)), pod("db", prio=5000, req=R(1.5, 6 * GI), pdb=True)]

    def test_nothing_to_preempt_when_it_fits(self):
        # the node is 8 cores and 32 GiB; the four pods request 7.5 cores and 30 GiB, so 0.5 cores and 2 GiB are free (the first draft asked for
        # a whole core, which does not fit: wrong arithmetic in the test, not in the code)
        r = wd.preemption(pod("new", prio=2000, req=R(0.5, 2 * GI)), self.full_node(), NODE)
        self.assertEqual((r["fits_without"], r["victims"]), (True, []))

    def test_lowest_priority_pods_go_first_and_only_as_many_as_needed(self):
        r = wd.preemption(pod("new", prio=2000, req=R(2, 8 * GI)), self.full_node(), {"cpu": 7.5, "memory": 30 * GI})
        self.assertEqual([v["name"] for v in r["victims"]], ["batch-1"])

    def test_equal_or_higher_priority_is_never_a_victim(self):
        r = wd.preemption(pod("new", prio=1000, req=R(6, 24 * GI)), self.full_node(), {"cpu": 7.5, "memory": 30 * GI})
        names = [v["name"] for v in r["victims"]]
        self.assertNotIn("web", names)
        self.assertNotIn("db", names)

    def test_not_enough_even_with_every_lower_priority_pod_gone(self):
        r = wd.preemption(pod("huge", prio=100, req=R(6, 24 * GI)), self.full_node(), {"cpu": 7.5, "memory": 30 * GI})
        self.assertEqual(r["victims"], [])
        self.assertFalse(r["possible"])

    def test_preemption_policy_never_does_not_preempt(self):
        r = wd.preemption(pod("polite", prio=9000, req=R(2, 8 * GI), policy="Never"), self.full_node(), {"cpu": 7.5, "memory": 30 * GI})
        self.assertEqual(r["victims"], [])
        self.assertIn("preemptionPolicy", r["note"])

    def test_pdb_protected_pods_are_avoided_when_another_victim_works(self):
        pods = [pod("protected", prio=0, req=R(2, 8 * GI), pdb=True), pod("plain", prio=0, req=R(2, 8 * GI))]
        r = wd.preemption(pod("new", prio=10, req=R(2, 8 * GI)), pods, {"cpu": 4, "memory": 16 * GI})
        self.assertEqual([v["name"] for v in r["victims"]], ["plain"])
        self.assertEqual(r["pdb_violations"], [])

    def test_a_pdb_protected_victim_is_reported_when_unavoidable(self):
        pods = [pod("protected", prio=0, req=R(2, 8 * GI), pdb=True)]
        r = wd.preemption(pod("new", prio=10, req=R(2, 8 * GI)), pods, {"cpu": 2, "memory": 8 * GI})
        self.assertEqual(r["pdb_violations"], ["protected"])

    def test_redundant_victims_are_reprieved(self):
        pods = [pod("a-small", prio=0, req=R(0.5, 1 * GI)), pod("b-big", prio=0, req=R(4, 16 * GI))]
        r = wd.preemption(pod("new", prio=10, req=R(4, 16 * GI)), pods, {"cpu": 4.5, "memory": 17 * GI})
        self.assertEqual([v["name"] for v in r["victims"]], ["b-big"])


class TestInputAndReport(unittest.TestCase):
    def test_load(self):
        data = {"node": {"cpu": 8, "memory": 32 * GI}, "pods": [pod("a")], "pending": pod("p")}
        self.assertEqual(wd.load(json.dumps(data))["node"]["cpu"], 8)

    def test_bad_input(self):
        for bad in ("nope", "[]", json.dumps({"node": {}, "pods": []}), json.dumps({"node": {"cpu": 1, "memory": 1}, "pods": "x"})):
            with self.assertRaises(ValueError):
                wd.load(bad)

    def test_report_names_the_three_deciders_and_the_lesson(self):
        data = {"node": NODE, "pending": pod("new", prio=2000, req=R(2, 8 * GI)),
                "pods": [pod("batch", prio=0, req=R(2, 8 * GI), use={"memory": 12 * GI}), pod("web", prio=1000, req=R(2, 8 * GI), use={"memory": 4 * GI})]}
        t = wd.report(data)
        for w in ("scheduler preemption", "kubelet eviction", "Linux OOM killer", "ignores priority"):
            self.assertIn(w, t)
        self.assertNotIn("\u2014", t)


class TestPerf(unittest.TestCase):
    def test_500_pods_under_a_second(self):
        pods = [pod(f"p{i}", prio=i % 7, req=R(0.1, 100 * MI), lim=R(0.5, 400 * MI), use={"memory": (50 + i % 200) * MI}) for i in range(500)]
        t = time.time()
        wd.eviction_order(pods)
        wd.oom_order(pods, NODE)
        wd.preemption(pod("new", prio=100, req=R(4, 8 * GI)), pods, {"cpu": 8, "memory": 32 * GI})
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
