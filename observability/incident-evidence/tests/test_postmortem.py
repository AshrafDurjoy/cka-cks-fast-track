"""Tests for postmortem.py, which turns an evidence folder into a draft postmortem. Written before the code.
Status: run on the work Mac with fixture text. kubectl column layouts are from memory, not checked.

Run: python3 observability/incident-evidence/tests/test_postmortem.py   (stdlib only)
"""

import hashlib
import json
import os
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE)
import postmortem  # noqa: E402

PODS = """NAME      READY   STATUS             RESTARTS      AGE   IP          NODE
api-1     0/1     CrashLoopBackOff   5 (30s ago)   10m   10.0.0.4    n1
web-1     1/1     Running            0             10m   10.0.0.5    n1
job-1     0/1     Completed          0             10m   10.0.0.6    n2
"""
SLICES = """NAME            ADDRESSTYPE   PORTS   ENDPOINTS   AGE
api-x7k2p       IPv4          8080    <unset>     10m
web-q9d4z       IPv4          80      10.0.0.5    10m
"""
EVENTS = """LAST SEEN   TYPE      REASON      OBJECT      MESSAGE
9m          Normal    Scheduled   pod/api-1   Successfully assigned shop/api-1 to n1
5m          Warning   BackOff     pod/api-1   Back-off restarting failed container
2m          Warning   Unhealthy   pod/api-1   Readiness probe failed: connection refused
"""


def make_folder(d, mutate=None):
    files = {"pods.txt": PODS, "endpointslices.txt": SLICES, "events.txt": EVENTS, "services.txt": "NAME TYPE\napi ClusterIP\n"}
    cmds = []
    for name, text in files.items():
        with open(os.path.join(d, name), "w") as f:
            f.write(text)
        cmds.append({"name": name[:-4], "args": ["get", name[:-4]], "rc": 0,
                     "sha256": hashlib.sha256(text.encode()).hexdigest(), "bytes": len(text)})
    m = {"namespace": "shop", "captured_at": 1_700_000_000, "restarted_pods": ["api-1"], "commands": cmds}
    if mutate:
        mutate(m, d)
    with open(os.path.join(d, "manifest.json"), "w") as f:
        json.dump(m, f)
    return m


class TestParse(unittest.TestCase):
    def test_unhealthy_pods(self):
        bad = postmortem.unhealthy_pods(PODS)
        self.assertEqual([p["name"] for p in bad], ["api-1"])
        self.assertEqual(bad[0]["status"], "CrashLoopBackOff")

    def test_completed_pods_are_not_flagged(self):
        self.assertNotIn("job-1", [p["name"] for p in postmortem.unhealthy_pods(PODS)])

    def test_services_without_endpoints(self):
        self.assertEqual(postmortem.services_without_endpoints(SLICES), ["api"])

    def test_warning_events_in_order(self):
        w = postmortem.warning_events(EVENTS)
        self.assertEqual([e["reason"] for e in w], ["BackOff", "Unhealthy"])

    def test_empty_text_gives_empty_lists(self):
        self.assertEqual(postmortem.unhealthy_pods(""), [])
        self.assertEqual(postmortem.services_without_endpoints(""), [])
        self.assertEqual(postmortem.warning_events(""), [])


class TestBuild(unittest.TestCase):
    def test_draft_names_findings_and_leaves_judgement_blank(self):
        with tempfile.TemporaryDirectory() as d:
            make_folder(d)
            md = postmortem.build(d)
        self.assertIn("api-1", md)
        self.assertIn("CrashLoopBackOff", md)
        self.assertIn("api", md.split("Services with no ready endpoints")[1][:200])
        self.assertIn("Readiness probe failed", md)
        for heading in ("Root cause", "Contributing factors", "What went well", "Actions"):
            self.assertIn(heading, md)
        self.assertIn("TO FILL", md.split("Root cause")[1][:120])

    def test_never_states_a_root_cause(self):
        with tempfile.TemporaryDirectory() as d:
            make_folder(d)
            md = postmortem.build(d)
        self.assertNotIn("root cause was", md.lower())
        self.assertIn("hypothes", md.lower())

    def test_changed_file_is_flagged(self):
        with tempfile.TemporaryDirectory() as d:
            make_folder(d)
            with open(os.path.join(d, "events.txt"), "a") as f:
                f.write("edited later\n")
            md = postmortem.build(d)
        self.assertIn("CHANGED SINCE CAPTURE", md)
        self.assertIn("events", md.split("CHANGED SINCE CAPTURE")[1][:200])

    def test_missing_file_and_failed_command_are_listed(self):
        def mutate(m, d):
            os.remove(os.path.join(d, "services.txt"))
            m["commands"].append({"name": "endpointslices-2", "args": ["get"], "rc": 1, "sha256": "0" * 64, "bytes": 0})
        with tempfile.TemporaryDirectory() as d:
            make_folder(d, mutate)
            md = postmortem.build(d)
        self.assertIn("MISSING", md)
        self.assertIn("endpointslices-2", md)

    def test_no_manifest_raises(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):
                postmortem.build(d)

    def test_no_em_dashes_or_emoji_in_output(self):
        with tempfile.TemporaryDirectory() as d:
            make_folder(d)
            md = postmortem.build(d)
        self.assertNotIn("\u2014", md)
        self.assertTrue(all(ord(c) < 0x2500 for c in md))


class TestPerf(unittest.TestCase):
    def test_5000_pods_and_events_under_a_second(self):
        pods = "NAME READY STATUS RESTARTS AGE\n" + "".join(f"p{i} 0/1 Error 1 1m\n" for i in range(5000))
        events = "LAST SEEN TYPE REASON OBJECT MESSAGE\n" + "".join(f"1m Warning BackOff pod/p{i} back-off x\n" for i in range(5000))
        t = time.time()
        postmortem.unhealthy_pods(pods)
        postmortem.warning_events(events)
        self.assertLess(time.time() - t, 1.0)


if __name__ == "__main__":
    unittest.main()
