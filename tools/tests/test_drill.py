import os
import tempfile
import unittest

from tools import drill


class ParseTest(unittest.TestCase):
    def test_parse_scenario_path(self):
        s = drill.parse_scenario("cka/troubleshooting/03-service-no-endpoints")
        self.assertEqual((s.track, s.domain, s.number), ("cka", "troubleshooting", 3))

    def test_parse_rejects_non_scenario(self):
        with self.assertRaises(ValueError):
            drill.parse_scenario("docs/tracker.md")

    def test_format_duration(self):
        self.assertEqual(drill.format_duration(0), "0:00")
        self.assertEqual(drill.format_duration(75), "1:15")
        self.assertEqual(drill.format_duration(3725), "62:05")


class TimingsTest(unittest.TestCase):
    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".csv")
        os.close(fd)
        os.remove(self.path)

    def tearDown(self):
        if os.path.exists(self.path):
            os.remove(self.path)

    def test_append_creates_header_and_counts_attempts(self):
        drill.append_timing(self.path, "cka/storage/01-a", 120, "2027-01-01")
        drill.append_timing(self.path, "cka/storage/01-a", 90, "2027-01-02")
        rows = drill.load_timings(self.path)
        self.assertEqual([r["attempt"] for r in rows], ["1", "2"])
        self.assertEqual(rows[1]["seconds"], "90")

    def test_load_missing_file_is_empty(self):
        self.assertEqual(drill.load_timings(self.path), [])


class SummaryTest(unittest.TestCase):
    SCENARIOS = [
        "cka/troubleshooting/01-a",
        "cka/troubleshooting/02-b",
        "cka/storage/01-c",
    ]
    ROWS = [
        {"scenario": "cka/troubleshooting/01-a", "seconds": "300", "attempt": "1", "date": "d"},
        {"scenario": "cka/troubleshooting/01-a", "seconds": "200", "attempt": "2", "date": "d"},
    ]

    def test_summarize_counts_timed_and_best(self):
        summary = drill.summarize(self.SCENARIOS, self.ROWS)
        ts = summary[("cka", "troubleshooting")]
        self.assertEqual((ts["total"], ts["timed"]), (2, 1))
        self.assertEqual(ts["best"]["cka/troubleshooting/01-a"], 200)
        self.assertEqual(summary[("cka", "storage")]["timed"], 0)

    def test_next_prefers_untimed_in_weight_order(self):
        self.assertEqual(drill.next_scenario(self.SCENARIOS, self.ROWS, "cka"), "cka/troubleshooting/02-b")

    def test_next_returns_slowest_when_all_timed(self):
        rows = self.ROWS + [
            {"scenario": "cka/troubleshooting/02-b", "seconds": "100", "attempt": "1", "date": "d"},
            {"scenario": "cka/storage/01-c", "seconds": "400", "attempt": "1", "date": "d"},
        ]
        self.assertEqual(drill.next_scenario(self.SCENARIOS, rows, "cka"), "cka/storage/01-c")

    def test_extract_section(self):
        text = "# T\n## Scenario\nfix it\nnow\n## Solution\nsecret\n"
        self.assertEqual(drill.extract_section(text, "Scenario"), "fix it\nnow")


if __name__ == "__main__":
    unittest.main()
