"""Tests for infra_parsing. Written before the solutions. Status: not run."""

import unittest

from coding.tests._load import load

ip = load("infra_parsing")

LOG = """\
2026-12-01T10:00:00Z INFO starting
2026-12-01T10:00:01Z WARN slow disk
2026-12-01T10:00:02Z ERROR db timeout
2026-12-01T10:00:03Z ERROR db timeout
garbage line
"""

ACCESS = """\
10.0.0.1 - - [01/Dec/2026:10:00:00 +0000] "GET / HTTP/1.1" 200 612
10.0.0.2 - - [01/Dec/2026:10:00:01 +0000] "GET /api HTTP/1.1" 500 12
10.0.0.1 - - [01/Dec/2026:10:00:02 +0000] "POST /api HTTP/1.1" 503 12
10.0.0.3 - - [01/Dec/2026:10:00:03 +0000] "GET /health HTTP/1.1" 200 2
"""


class InfraParsing(unittest.TestCase):
    def test_count_levels(self):
        self.assertEqual(ip.count_levels(LOG), {"INFO": 1, "WARN": 1, "ERROR": 2})

    def test_status_summary(self):
        s = ip.status_summary(ACCESS)
        self.assertEqual(s["by_class"], {"2xx": 2, "5xx": 2})
        self.assertEqual(s["error_rate"], 0.5)
        self.assertEqual(s["top_paths_5xx"], [("/api", 2)])

    def test_not_ready_pods(self):
        data = {"items": [
            {"metadata": {"namespace": "a", "name": "ok"},
             "status": {"conditions": [{"type": "Ready", "status": "True"}]}},
            {"metadata": {"namespace": "a", "name": "bad"},
             "status": {"conditions": [{"type": "Ready", "status": "False"}]}},
            {"metadata": {"namespace": "b", "name": "nocond"}, "status": {}},
        ]}
        self.assertEqual(ip.not_ready_pods(data), ["a/bad", "b/nocond"])

    def test_overlapping_cidrs(self):
        out = ip.overlapping_cidrs(["10.0.0.0/16", "10.0.1.0/24", "10.1.0.0/16", "192.168.0.0/24"])
        self.assertEqual(out, [("10.0.0.0/16", "10.0.1.0/24")])

    def test_semver_sort(self):
        self.assertEqual(ip.semver_sort(["v1.10.0", "v1.2.3", "1.9.12", "v1.10.1"]),
                         ["v1.2.3", "1.9.12", "v1.10.0", "v1.10.1"])


if __name__ == "__main__":
    unittest.main()
