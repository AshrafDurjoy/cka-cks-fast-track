#!/usr/bin/env python3
"""Unit tests for CrashLoopBackOff troubleshooter."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import crashloop_analyzer as m


class TestExitCodeAnalysis(unittest.TestCase):
    """Test exit code interpretation."""

    def test_exit_code_0(self):
        """Exit code 0 is success."""
        result = m.interpret_exit_code(0)
        self.assertEqual(result["category"], "success")

    def test_exit_code_1(self):
        """Exit code 1 is application error."""
        result = m.interpret_exit_code(1)
        self.assertEqual(result["category"], "application_error")

    def test_exit_code_137(self):
        """Exit code 137 is OOMKilled (128+9)."""
        result = m.interpret_exit_code(137)
        self.assertEqual(result["category"], "oom_killed")
        self.assertIn("SIGKILL", result["signal"])

    def test_exit_code_143(self):
        """Exit code 143 is SIGTERM (128+15)."""
        result = m.interpret_exit_code(143)
        self.assertEqual(result["category"], "terminated")
        self.assertIn("SIGTERM", result["signal"])

    def test_exit_code_139(self):
        """Exit code 139 is SIGSEGV (128+11)."""
        result = m.interpret_exit_code(139)
        self.assertEqual(result["category"], "crash")
        self.assertIn("SIGSEGV", result["signal"])


class TestContainerStatus(unittest.TestCase):
    """Test container status parsing."""

    def test_crashloop_status(self):
        """Detect CrashLoopBackOff."""
        pod = {
            "status": {
                "containerStatuses": [{
                    "name": "app",
                    "restartCount": 5,
                    "state": {"waiting": {"reason": "CrashLoopBackOff"}},
                    "lastState": {"terminated": {"exitCode": 1}}
                }]
            }
        }
        status = m.get_container_status(pod, "app")
        self.assertEqual(status["reason"], "CrashLoopBackOff")
        self.assertEqual(status["last_exit_code"], 1)
        self.assertEqual(status["restart_count"], 5)

    def test_oom_killed_status(self):
        """Detect OOMKilled."""
        pod = {
            "status": {
                "containerStatuses": [{
                    "name": "app",
                    "restartCount": 3,
                    "state": {"waiting": {"reason": "CrashLoopBackOff"}},
                    "lastState": {"terminated": {"exitCode": 137, "reason": "OOMKilled"}}
                }]
            }
        }
        status = m.get_container_status(pod, "app")
        self.assertEqual(status["last_exit_code"], 137)
        self.assertEqual(status["termination_reason"], "OOMKilled")


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_diagnose_oom(self):
        """Diagnose OOMKilled."""
        status = {"last_exit_code": 137, "termination_reason": "OOMKilled"}
        diag = m.diagnose_crashloop(status)
        self.assertEqual(diag["issue"], "oom_killed")

    def test_diagnose_config_error(self):
        """Diagnose config error from exit code 1."""
        status = {"last_exit_code": 1, "termination_reason": "Error"}
        diag = m.diagnose_crashloop(status)
        self.assertEqual(diag["issue"], "application_error")

    def test_diagnose_segfault(self):
        """Diagnose segmentation fault."""
        status = {"last_exit_code": 139, "termination_reason": "Error"}
        diag = m.diagnose_crashloop(status)
        self.assertEqual(diag["issue"], "crash")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_oom_recommendations(self):
        """Recommendations for OOMKilled."""
        diag = {"issue": "oom_killed"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("memory" in r.lower() or "limit" in r.lower() for r in recs))

    def test_app_error_recommendations(self):
        """Recommendations for application error."""
        diag = {"issue": "application_error"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("log" in r.lower() for r in recs))


class TestResourceCheck(unittest.TestCase):
    """Test resource limit checking."""

    def test_has_memory_limit(self):
        """Container has memory limit."""
        container = {"resources": {"limits": {"memory": "512Mi"}}}
        self.assertTrue(m.has_resource_limit(container, "memory"))

    def test_no_memory_limit(self):
        """Container has no memory limit."""
        container = {"resources": {}}
        self.assertFalse(m.has_resource_limit(container, "memory"))


if __name__ == "__main__":
    unittest.main()
