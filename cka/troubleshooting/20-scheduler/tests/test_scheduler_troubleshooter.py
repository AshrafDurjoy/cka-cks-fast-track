#!/usr/bin/env python3
"""Unit tests for Scheduler troubleshooter."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import scheduler_troubleshooter as m


class TestEventParsing(unittest.TestCase):
    """Test scheduler event parsing."""

    def test_parse_failed_scheduling(self):
        """Parse FailedScheduling event."""
        message = "0/3 nodes are available: 1 Insufficient cpu, 2 node(s) had taints"
        result = m.parse_scheduling_event(message)
        self.assertEqual(result["total_nodes"], 3)
        self.assertEqual(result["available_nodes"], 0)

    def test_parse_insufficient_resources(self):
        """Detect insufficient resources."""
        message = "0/3 nodes are available: 3 Insufficient memory"
        result = m.parse_scheduling_event(message)
        self.assertIn("memory", result["reasons"])

    def test_parse_taints(self):
        """Detect taint issues."""
        message = "0/3 nodes are available: 3 node(s) had taints that the pod didn't tolerate"
        result = m.parse_scheduling_event(message)
        self.assertIn("taints", result["reasons"])


class TestReasonClassification(unittest.TestCase):
    """Test reason classification."""

    def test_classify_cpu(self):
        """Classify CPU insufficiency."""
        reason = "Insufficient cpu"
        category = m.classify_scheduling_reason(reason)
        self.assertEqual(category, "resources")

    def test_classify_memory(self):
        """Classify memory insufficiency."""
        reason = "Insufficient memory"
        category = m.classify_scheduling_reason(reason)
        self.assertEqual(category, "resources")

    def test_classify_taints(self):
        """Classify taint issues."""
        reason = "node(s) had taints"
        category = m.classify_scheduling_reason(reason)
        self.assertEqual(category, "taints")

    def test_classify_affinity(self):
        """Classify affinity issues."""
        reason = "node affinity/selector"
        category = m.classify_scheduling_reason(reason)
        self.assertEqual(category, "affinity")


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_diagnose_resources(self):
        """Diagnose resource issue."""
        parsed = {"reasons": ["cpu", "memory"]}
        diag = m.diagnose_scheduling_failure(parsed)
        self.assertEqual(diag["issue"], "insufficient_resources")

    def test_diagnose_taints(self):
        """Diagnose taint issue."""
        parsed = {"reasons": ["taints"]}
        diag = m.diagnose_scheduling_failure(parsed)
        self.assertEqual(diag["issue"], "taint_mismatch")

    def test_diagnose_pvc(self):
        """Diagnose PVC binding issue."""
        parsed = {"reasons": ["volume"]}
        diag = m.diagnose_scheduling_failure(parsed)
        self.assertEqual(diag["issue"], "volume_binding")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_resource_recommendations(self):
        """Recommendations for resource issues."""
        diag = {"issue": "insufficient_resources"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("resource" in r.lower() or "request" in r.lower() for r in recs))

    def test_taint_recommendations(self):
        """Recommendations for taint issues."""
        diag = {"issue": "taint_mismatch"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("toleration" in r.lower() or "taint" in r.lower() for r in recs))


if __name__ == "__main__":
    unittest.main()
