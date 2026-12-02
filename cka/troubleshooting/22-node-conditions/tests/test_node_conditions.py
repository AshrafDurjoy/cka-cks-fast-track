#!/usr/bin/env python3
"""Unit tests for Node Conditions analyzer."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import node_conditions as m


class TestConditionParsing(unittest.TestCase):
    """Test condition parsing."""

    def test_ready_true(self):
        """Node Ready True is healthy."""
        cond = {"type": "Ready", "status": "True"}
        result = m.analyze_condition(cond)
        self.assertEqual(result["health"], "healthy")

    def test_ready_false(self):
        """Node Ready False is critical."""
        cond = {"type": "Ready", "status": "False"}
        result = m.analyze_condition(cond)
        self.assertEqual(result["health"], "critical")

    def test_memory_pressure(self):
        """MemoryPressure True is warning."""
        cond = {"type": "MemoryPressure", "status": "True"}
        result = m.analyze_condition(cond)
        self.assertEqual(result["health"], "warning")

    def test_disk_pressure(self):
        """DiskPressure True is warning."""
        cond = {"type": "DiskPressure", "status": "True"}
        result = m.analyze_condition(cond)
        self.assertEqual(result["health"], "warning")


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_diagnose_not_ready(self):
        """Diagnose NotReady."""
        conditions = [{"type": "Ready", "status": "False"}]
        diag = m.diagnose_node_conditions(conditions)
        self.assertEqual(diag["issue"], "not_ready")

    def test_diagnose_memory_pressure(self):
        """Diagnose MemoryPressure."""
        conditions = [
            {"type": "Ready", "status": "True"},
            {"type": "MemoryPressure", "status": "True"},
        ]
        diag = m.diagnose_node_conditions(conditions)
        self.assertEqual(diag["issue"], "memory_pressure")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_not_ready_recommendations(self):
        """Recommendations for NotReady."""
        diag = {"issue": "not_ready"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("kubelet" in r.lower() for r in recs))

    def test_memory_recommendations(self):
        """Recommendations for memory pressure."""
        diag = {"issue": "memory_pressure"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("memory" in r.lower() or "evict" in r.lower() for r in recs))


if __name__ == "__main__":
    unittest.main()
