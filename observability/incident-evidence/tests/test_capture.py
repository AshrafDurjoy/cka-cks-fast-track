"""Tests for the incident evidence capture. Written before capture.py. Status: run on the work Mac, fake runner only.

Run: python3 observability/incident-evidence/tests/test_capture.py   (stdlib only)
"""

import json
import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import capture  # noqa: E402

PODS_JSON = json.dumps({"items": [
    {"metadata": {"name": "api-1"}, "status": {"containerStatuses": [{"restartCount": 3}]}},
    {"metadata": {"name": "web-1"}, "status": {"containerStatuses": [{"restartCount": 0}]}},
    {"metadata": {"name": "job-1"}, "status": {}},
]})


class FakeRunner:
    def __init__(self, fail_on=None):
        self.calls = []
        self.fail_on = fail_on or ()

    def __call__(self, args):
        self.calls.append(list(args))
        if any(f in args for f in self.fail_on):
            return 1, "", "boom"
        if args[:2] == ["get", "pods"] and "json" in args:
            return 0, PODS_JSON, ""
        return 0, "out:" + " ".join(args), ""


class TestPlan(unittest.TestCase):
    def test_plan_covers_events_pods_services_endpoints(self):
        plan = capture.plan("shop", restarted=["api-1"])
        names = [p["name"] for p in plan]
        for want in ("events", "pods", "services", "endpointslices", "describe-api-1", "logs-previous-api-1", "logs-api-1"):
            self.assertIn(want, names)

    def test_every_command_is_read_only(self):
        for p in capture.plan("shop", restarted=["a", "b"]):
            self.assertIn(p["args"][0], capture.READ_VERBS)

    def test_secrets_are_never_read(self):
        with self.assertRaises(ValueError):
            capture.check_args(["get", "secrets", "-n", "shop"])
        with self.assertRaises(ValueError):
            capture.check_args(["get", "pods,secrets", "-n", "shop"])

    def test_write_verbs_refused(self):
        for verb in ("delete", "apply", "patch", "exec", "edit", "scale"):
            with self.assertRaises(ValueError):
                capture.check_args([verb, "pod", "x"])

    def test_bad_namespace_refused(self):
        for ns in ("", "Shop", "a b", "x;rm", "-A", "a" * 64, "$(id)"):
            with self.assertRaises(ValueError, msg=ns):
                capture.plan(ns, restarted=[])

    def test_bad_pod_name_refused(self):
        with self.assertRaises(ValueError):
            capture.plan("shop", restarted=["../etc/passwd"])


class TestCapture(unittest.TestCase):
    def test_writes_files_and_manifest(self):
        with tempfile.TemporaryDirectory() as d:
            run = FakeRunner()
            m = capture.capture("shop", d, run, now=lambda: 1_700_000_000)
            files = set(os.listdir(os.path.join(d, "shop-1700000000")))
            self.assertIn("manifest.json", files)
            self.assertIn("events.txt", files)
            self.assertIn("logs-previous-api-1.txt", files)
            self.assertNotIn("logs-previous-web-1.txt", files)  # no restarts, no previous logs
            self.assertEqual(m["namespace"], "shop")
            self.assertTrue(all(len(c["sha256"]) == 64 for c in m["commands"]))

    def test_restarted_pods_come_from_the_cluster(self):
        with tempfile.TemporaryDirectory() as d:
            run = FakeRunner()
            capture.capture("shop", d, run, now=lambda: 5)
            logs_prev = [c for c in run.calls if "--previous" in c]
            self.assertEqual(len(logs_prev), 1)
            self.assertIn("api-1", logs_prev[0])

    def test_one_failure_does_not_stop_the_rest(self):
        with tempfile.TemporaryDirectory() as d:
            run = FakeRunner(fail_on=("endpointslices",))
            m = capture.capture("shop", d, run, now=lambda: 7)
            bad = [c for c in m["commands"] if c["rc"] != 0]
            self.assertEqual([c["name"] for c in bad], ["endpointslices"])
            self.assertIn("events", [c["name"] for c in m["commands"]])

    def test_events_sorted_by_time(self):
        plan = {p["name"]: p["args"] for p in capture.plan("shop", restarted=[])}
        self.assertIn("--sort-by=.lastTimestamp", plan["events"])

    def test_output_files_stay_inside_the_folder(self):
        with tempfile.TemporaryDirectory() as d:
            capture.capture("shop", d, FakeRunner(), now=lambda: 9)
            for root, _, files in os.walk(d):
                self.assertTrue(os.path.realpath(root).startswith(os.path.realpath(d)))


class TestPerf(unittest.TestCase):
    def test_capture_of_200_restarted_pods_is_fast(self):
        pods = json.dumps({"items": [
            {"metadata": {"name": f"p{i}"}, "status": {"containerStatuses": [{"restartCount": 1}]}} for i in range(200)]})

        def run(args):
            if args[:2] == ["get", "pods"] and "json" in args:
                return 0, pods, ""
            return 0, "x" * 2000, ""

        with tempfile.TemporaryDirectory() as d:
            t = time.time()
            capture.capture("shop", d, run, now=lambda: 1)
            self.assertLess(time.time() - t, 2.0)


if __name__ == "__main__":
    unittest.main()
