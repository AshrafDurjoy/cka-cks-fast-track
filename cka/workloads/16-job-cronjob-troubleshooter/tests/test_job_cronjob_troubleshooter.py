#!/usr/bin/env python3
"""Unit tests for Job/CronJob troubleshooter."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import job_cronjob_troubleshooter as m


class TestJobStatus(unittest.TestCase):
    """Test job status parsing."""

    def test_succeeded(self):
        """Job succeeded."""
        status = {"succeeded": 1, "failed": 0}
        result = m.analyze_job_status(status)
        self.assertEqual(result["status"], "succeeded")

    def test_failed(self):
        """Job failed."""
        status = {"succeeded": 0, "failed": 3}
        result = m.analyze_job_status(status)
        self.assertEqual(result["status"], "failed")

    def test_running(self):
        """Job running."""
        status = {"active": 1}
        result = m.analyze_job_status(status)
        self.assertEqual(result["status"], "running")


class TestCronExpression(unittest.TestCase):
    """Test cron expression parsing."""

    def test_every_minute(self):
        """Parse every minute."""
        desc = m.describe_cron("* * * * *")
        self.assertIn("minute", desc.lower())

    def test_daily(self):
        """Parse daily at midnight."""
        desc = m.describe_cron("0 0 * * *")
        self.assertIn("daily", desc.lower())


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_backoff_limit(self):
        """Diagnose backoff limit reached."""
        diag = m.diagnose_job_issue("backofflimit reached")
        self.assertEqual(diag["issue"], "backoff_limit")

    def test_deadline_exceeded(self):
        """Diagnose deadline exceeded."""
        diag = m.diagnose_job_issue("deadline exceeded")
        self.assertEqual(diag["issue"], "deadline_exceeded")


if __name__ == "__main__":
    unittest.main()
