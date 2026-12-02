#!/usr/bin/env python3
"""Unit tests for Deployment rollback troubleshooter."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
import deployment_rollback as m


class TestRolloutStatus(unittest.TestCase):
    def test_complete(self):
        status = {"conditions": [{"type": "Progressing", "status": "True", "reason": "NewReplicaSetAvailable"}]}
        self.assertEqual(m.analyze_rollout_status(status)["status"], "complete")

    def test_progressing(self):
        status = {"conditions": [{"type": "Progressing", "status": "True", "reason": "ReplicaSetUpdated"}]}
        self.assertEqual(m.analyze_rollout_status(status)["status"], "progressing")

    def test_failed(self):
        status = {"conditions": [{"type": "Progressing", "status": "False", "reason": "ProgressDeadlineExceeded"}]}
        self.assertEqual(m.analyze_rollout_status(status)["status"], "failed")


class TestRevision(unittest.TestCase):
    def test_rollback_command(self):
        cmd = m.get_rollback_command("nginx", 2)
        self.assertIn("undo", cmd)
        self.assertIn("revision=2", cmd)


class TestRecommendations(unittest.TestCase):
    def test_failed_recommendations(self):
        diag = {"issue": "deadline_exceeded"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("rollback" in r.lower() for r in recs))


if __name__ == "__main__":
    unittest.main()
