"""Tests for pdb_check.py, a pre-drain checker for PodDisruptionBudgets. Written before the code.
Status: run on the work Mac with fixture JSON. Rules come from search snippets (AKS, EKS and vendor upgrade guides), not from
the Kubernetes docs: the PDB docs page opened returned only navigation. Percent rounding is from memory.

Run: python3 cka/cluster-admin/10-drain-pdb-readiness/tests/test_pdb_check.py   (stdlib only)
"""

import json
import os
import sys
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import pdb_check as pc  # noqa: E402


def pod(name, labels, ready=True, ns="shop", phase="Running", deleting=False):
    md = {"name": name, "namespace": ns, "labels": labels}
    if deleting:
        md["deletionTimestamp"] = "2026-12-01T00:00:00Z"
    return {"kind": "Pod", "metadata": md,
            "status": {"phase": phase, "conditions": [{"type": "Ready", "status": "True" if ready else "False"}]}}


def pdb(name, selector, ns="shop", min_available=None, max_unavailable=None, allowed=None):
    spec = {"selector": selector}
    if min_available is not None:
        spec["minAvailable"] = min_available
    if max_unavailable is not None:
        spec["maxUnavailable"] = max_unavailable
    d = {"kind": "PodDisruptionBudget", "metadata": {"name": name, "namespace": ns}, "spec": spec, "status": {}}
    if allowed is not None:
        d["status"]["disruptionsAllowed"] = allowed
    return d


def lst(*items):
    return {"kind": "List", "items": list(items)}


API = {"matchLabels": {"app": "api"}}


def kinds(findings):
    return sorted(f["kind"] for f in findings)


class TestSelector(unittest.TestCase):
    def test_match_labels(self):
        self.assertTrue(pc.selects({"matchLabels": {"app": "api"}}, {"app": "api", "x": "1"}))
        self.assertFalse(pc.selects({"matchLabels": {"app": "api"}}, {"app": "web"}))

    def test_match_expressions(self):
        s = {"matchExpressions": [{"key": "tier", "operator": "In", "values": ["a", "b"]}]}
        self.assertTrue(pc.selects(s, {"tier": "a"}))
        self.assertFalse(pc.selects(s, {"tier": "c"}))
        self.assertTrue(pc.selects({"matchExpressions": [{"key": "k", "operator": "NotIn", "values": ["x"]}]}, {}))
        self.assertTrue(pc.selects({"matchExpressions": [{"key": "k", "operator": "Exists"}]}, {"k": ""}))
        self.assertTrue(pc.selects({"matchExpressions": [{"key": "k", "operator": "DoesNotExist"}]}, {}))

    def test_empty_selector_matches_all_and_missing_matches_none(self):
        self.assertTrue(pc.selects({}, {"a": "b"}))
        self.assertFalse(pc.selects(None, {"a": "b"}))


class TestAllowed(unittest.TestCase):
    def test_min_available_integer(self):
        self.assertEqual(pc.allowed_disruptions({"minAvailable": 2}, total=3, healthy=3), 1)
        self.assertEqual(pc.allowed_disruptions({"minAvailable": 3}, total=3, healthy=3), 0)

    def test_min_available_percent_rounds_up(self):
        self.assertEqual(pc.allowed_disruptions({"minAvailable": "50%"}, total=3, healthy=3), 1)  # needs 2 of 3

    def test_max_unavailable(self):
        self.assertEqual(pc.allowed_disruptions({"maxUnavailable": 1}, total=3, healthy=3), 1)
        self.assertEqual(pc.allowed_disruptions({"maxUnavailable": 0}, total=3, healthy=3), 0)
        self.assertEqual(pc.allowed_disruptions({"maxUnavailable": "0%"}, total=3, healthy=3), 0)

    def test_unhealthy_pod_uses_up_the_budget(self):
        self.assertEqual(pc.allowed_disruptions({"minAvailable": 2}, total=3, healthy=2), 0)

    def test_never_negative(self):
        self.assertEqual(pc.allowed_disruptions({"minAvailable": 5}, total=3, healthy=3), 0)


class TestFindings(unittest.TestCase):
    def pods(self, n, ready=True):
        return [pod(f"api-{i}", {"app": "api"}, ready=ready) for i in range(n)]

    def test_healthy_budget_with_room_has_no_findings(self):
        self.assertEqual(pc.check(lst(*self.pods(3), pdb("api", API, min_available=2))), [])

    def test_min_available_equals_replicas_blocks_drain(self):
        f = pc.check(lst(*self.pods(2), pdb("api", API, min_available=2)))
        self.assertEqual(kinds(f), ["no-disruption-allowed"])
        self.assertEqual(f[0]["severity"], "block")

    def test_single_replica_with_min_available_one(self):
        f = pc.check(lst(*self.pods(1), pdb("api", API, min_available=1)))
        self.assertEqual(kinds(f), ["no-disruption-allowed"])
        self.assertIn("1 pod", f[0]["detail"])

    def test_unready_pod_is_named_as_the_cause(self):
        items = self.pods(2) + [pod("api-bad", {"app": "api"}, ready=False)]
        f = pc.check(lst(*items, pdb("api", API, min_available=2)))
        self.assertEqual(kinds(f), ["unready-pod-uses-budget"])
        self.assertIn("api-bad", f[0]["detail"])

    def test_two_pdbs_on_one_pod_block_eviction(self):
        f = pc.check(lst(*self.pods(3), pdb("a", API, min_available=1), pdb("b", {"matchLabels": {"app": "api"}}, max_unavailable=1)))
        self.assertIn("overlapping-pdbs", kinds(f))
        o = [x for x in f if x["kind"] == "overlapping-pdbs"][0]
        self.assertEqual(o["severity"], "block")
        self.assertIn("a", o["detail"])
        self.assertIn("b", o["detail"])

    def test_pdb_in_other_namespace_does_not_overlap(self):
        items = self.pods(3) + [pdb("a", API, min_available=1), pdb("b", API, min_available=1, ns="other")]
        self.assertNotIn("overlapping-pdbs", kinds(pc.check(lst(*items))))

    def test_pdb_matching_no_pods_is_a_warning(self):
        f = pc.check(lst(*self.pods(2), pdb("ghost", {"matchLabels": {"app": "nope"}}, min_available=1)))
        self.assertEqual(kinds(f), ["matches-no-pods"])
        self.assertEqual(f[0]["severity"], "warn")

    def test_status_that_disagrees_with_spec_is_a_warning(self):
        f = pc.check(lst(*self.pods(3), pdb("api", API, min_available=2, allowed=0)))
        self.assertEqual(kinds(f), ["status-disagrees"])
        self.assertEqual(f[0]["severity"], "warn")

    def test_terminating_and_finished_pods_are_ignored(self):
        items = self.pods(2) + [pod("old", {"app": "api"}, deleting=True), pod("done", {"app": "api"}, phase="Succeeded")]
        self.assertEqual(pc.check(lst(*items, pdb("api", API, min_available=1))), [])


class TestReport(unittest.TestCase):
    def test_report_exit_code_and_text(self):
        data = lst(pod("api-0", {"app": "api"}), pdb("api", API, min_available=1))
        text, code = pc.report(data)
        self.assertEqual(code, 1)
        self.assertIn("no-disruption-allowed", text)
        self.assertIn("shop/api", text)
        self.assertNotIn("\u2014", text)

    def test_clean_cluster_exit_zero(self):
        text, code = pc.report(lst(pod("api-0", {"app": "api"}), pod("api-1", {"app": "api"}), pdb("api", API, min_available=1)))
        self.assertEqual(code, 0)
        self.assertIn("No drain blockers", text)

    def test_warnings_alone_exit_zero(self):
        _, code = pc.report(lst(pdb("ghost", {"matchLabels": {"app": "nope"}}, min_available=1)))
        self.assertEqual(code, 0)

    def test_bad_input_raises_value_error(self):
        with self.assertRaises(ValueError):
            pc.check({"not": "a list"})


class TestPerf(unittest.TestCase):
    def test_5000_pods_and_500_pdbs_under_a_second(self):
        items = []
        for i in range(500):
            ns = f"ns{i}"
            items += [pod(f"p{j}", {"app": "x"}, ns=ns) for j in range(10)]
            items.append(pdb("b", {"matchLabels": {"app": "x"}}, ns=ns, min_available=5))
        t = time.time()
        self.assertEqual(pc.check(lst(*items)), [])
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
