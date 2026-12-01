"""Tests for the mock exam scorer. Written before mock.py. Status: not run."""

import unittest

from tools.python import mock

TASKS = """\
# domain        points  scenario
troubleshooting	10	cka/troubleshooting/06-crashloop-bad-command
troubleshooting	5	cka/troubleshooting/07-image-pull
cluster-admin	10	cka/cluster-admin/05-user-csr-rbac

networking	5	cka/networking/01-clusterip-dns
"""


class Parse(unittest.TestCase):
    def test_skips_comments_and_blank_lines(self):
        tasks = mock.parse_tasks(TASKS)
        self.assertEqual(len(tasks), 4)
        self.assertEqual(tasks[0], {"domain": "troubleshooting", "points": 10,
                                    "path": "cka/troubleshooting/06-crashloop-bad-command"})

    def test_bad_line_raises_with_line_number(self):
        with self.assertRaisesRegex(ValueError, "line 1"):
            mock.parse_tasks("troubleshooting\tten\tcka/x\n")

    def test_duplicate_scenario_raises(self):
        text = "storage\t5\tcka/storage/01\nstorage\t5\tcka/storage/01\n"
        with self.assertRaisesRegex(ValueError, "duplicate"):
            mock.parse_tasks(text)


class Weights(unittest.TestCase):
    def test_domain_totals(self):
        totals = mock.domain_totals(mock.parse_tasks(TASKS))
        self.assertEqual(totals, {"troubleshooting": 15, "cluster-admin": 10, "networking": 5})

    def test_check_weights_reports_each_mismatch(self):
        tasks = mock.parse_tasks(TASKS)
        problems = mock.check_weights(tasks, {"troubleshooting": 15, "cluster-admin": 10, "networking": 5, "storage": 10})
        self.assertEqual(problems, ["storage: 0 points, want 10"])

    def test_check_weights_clean(self):
        tasks = mock.parse_tasks(TASKS)
        self.assertEqual(mock.check_weights(tasks, {"troubleshooting": 15, "cluster-admin": 10, "networking": 5}), [])


class Score(unittest.TestCase):
    def test_score_counts_only_passed_tasks(self):
        tasks = mock.parse_tasks(TASKS)
        results = {
            "cka/troubleshooting/06-crashloop-bad-command": True,
            "cka/troubleshooting/07-image-pull": False,
            "cka/cluster-admin/05-user-csr-rbac": True,
        }
        s = mock.score(tasks, results)
        self.assertEqual(s["got"], 20)
        self.assertEqual(s["total"], 30)
        self.assertEqual(s["percent"], 66.7)
        self.assertEqual(s["by_domain"]["troubleshooting"], (10, 15))
        self.assertEqual(s["by_domain"]["networking"], (0, 5))
        self.assertEqual(s["missed"], ["cka/troubleshooting/07-image-pull", "cka/networking/01-clusterip-dns"])

    def test_parse_results(self):
        text = "cka/a\tPASS\ncka/b\tFAIL\n\n"
        self.assertEqual(mock.parse_results(text), {"cka/a": True, "cka/b": False})

    def test_verdict_uses_given_pass_mark(self):
        self.assertEqual(mock.verdict(66.7, 66), "PASS")
        self.assertEqual(mock.verdict(65.9, 66), "FAIL")
        self.assertEqual(mock.verdict(80.0, None), "no pass mark set")


class ShippedMock(unittest.TestCase):
    def test_mock_a_matches_exam_weights(self):
        with open("cka/mock/mock-a.tsv") as f:
            tasks = mock.parse_tasks(f.read())
        self.assertEqual(mock.check_weights(tasks, mock.CKA_WEIGHTS), [])
        self.assertEqual(sum(t["points"] for t in tasks), 100)


if __name__ == "__main__":
    unittest.main()
