#!/usr/bin/env python3
"""Unit tests for Node NotReady analyzer."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import node_notready_analyzer as m


class TestNodeConditions(unittest.TestCase):
    """Test node condition parsing."""

    def test_ready_node(self):
        """Node with Ready=True is ready."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "Ready", "status": "True", "reason": "KubeletReady"}
                ]
            }
        }
        self.assertTrue(m.is_node_ready(node))

    def test_notready_node(self):
        """Node with Ready=False is not ready."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "Ready", "status": "False", "reason": "KubeletNotReady"}
                ]
            }
        }
        self.assertFalse(m.is_node_ready(node))

    def test_unknown_ready(self):
        """Node with Ready=Unknown is not ready."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "Ready", "status": "Unknown", "reason": "NodeStatusUnknown"}
                ]
            }
        }
        self.assertFalse(m.is_node_ready(node))

    def test_no_conditions(self):
        """Node with no conditions is not ready."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {}
        }
        self.assertFalse(m.is_node_ready(node))


class TestPressureConditions(unittest.TestCase):
    """Test resource pressure detection."""

    def test_memory_pressure(self):
        """Detect memory pressure."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "MemoryPressure", "status": "True", "reason": "KubeletHasInsufficientMemory"}
                ]
            }
        }
        pressure = m.get_pressure_conditions(node)
        self.assertIn("MemoryPressure", [p["type"] for p in pressure])

    def test_disk_pressure(self):
        """Detect disk pressure."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "DiskPressure", "status": "True", "reason": "KubeletHasDiskPressure"}
                ]
            }
        }
        pressure = m.get_pressure_conditions(node)
        self.assertIn("DiskPressure", [p["type"] for p in pressure])

    def test_pid_pressure(self):
        """Detect PID pressure."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "PIDPressure", "status": "True", "reason": "KubeletHasInsufficientPID"}
                ]
            }
        }
        pressure = m.get_pressure_conditions(node)
        self.assertIn("PIDPressure", [p["type"] for p in pressure])

    def test_no_pressure(self):
        """Node without pressure returns empty."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "MemoryPressure", "status": "False"},
                    {"type": "DiskPressure", "status": "False"},
                    {"type": "PIDPressure", "status": "False"},
                ]
            }
        }
        pressure = m.get_pressure_conditions(node)
        self.assertEqual(len(pressure), 0)


class TestDiagnosis(unittest.TestCase):
    """Test node diagnosis logic."""

    def test_diagnose_kubelet_stopped(self):
        """Diagnose kubelet not running."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "Ready", "status": "Unknown", "reason": "NodeStatusUnknown", "message": "Kubelet stopped posting node status."}
                ]
            }
        }
        diag = m.diagnose_node(node)
        self.assertEqual(diag["issue"], "kubelet_stopped")

    def test_diagnose_memory_pressure(self):
        """Diagnose memory pressure."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "Ready", "status": "False", "reason": "KubeletNotReady"},
                    {"type": "MemoryPressure", "status": "True", "reason": "KubeletHasInsufficientMemory"}
                ]
            }
        }
        diag = m.diagnose_node(node)
        self.assertEqual(diag["issue"], "resource_pressure")
        self.assertIn("MemoryPressure", diag["detail"])

    def test_diagnose_disk_pressure(self):
        """Diagnose disk pressure."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "Ready", "status": "False", "reason": "KubeletNotReady"},
                    {"type": "DiskPressure", "status": "True", "reason": "KubeletHasDiskPressure"}
                ]
            }
        }
        diag = m.diagnose_node(node)
        self.assertEqual(diag["issue"], "resource_pressure")
        self.assertIn("DiskPressure", diag["detail"])

    def test_diagnose_cni_not_ready(self):
        """Diagnose CNI not initialized."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "Ready", "status": "False", "reason": "KubeletNotReady", "message": "runtime network not ready: NetworkReady=false reason:NetworkPluginNotReady"}
                ]
            }
        }
        diag = m.diagnose_node(node)
        self.assertEqual(diag["issue"], "cni_not_ready")

    def test_diagnose_healthy(self):
        """Healthy node returns no issue."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "Ready", "status": "True", "reason": "KubeletReady"},
                    {"type": "MemoryPressure", "status": "False"},
                    {"type": "DiskPressure", "status": "False"},
                ]
            }
        }
        diag = m.diagnose_node(node)
        self.assertEqual(diag["issue"], "none")


class TestRecommendations(unittest.TestCase):
    """Test recommendation generation."""

    def test_kubelet_stopped_recs(self):
        """Kubelet stopped recommendations."""
        diag = {"issue": "kubelet_stopped"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("systemctl" in r for r in recs))

    def test_memory_pressure_recs(self):
        """Memory pressure recommendations."""
        diag = {"issue": "resource_pressure", "detail": "MemoryPressure"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("memory" in r.lower() for r in recs))

    def test_disk_pressure_recs(self):
        """Disk pressure recommendations."""
        diag = {"issue": "resource_pressure", "detail": "DiskPressure"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("disk" in r.lower() for r in recs))

    def test_cni_recs(self):
        """CNI not ready recommendations."""
        diag = {"issue": "cni_not_ready"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("cni" in r.lower() or "network" in r.lower() for r in recs))


class TestTaintAnalysis(unittest.TestCase):
    """Test taint detection."""

    def test_unschedulable_taint(self):
        """Detect node.kubernetes.io/unschedulable taint."""
        node = {
            "metadata": {"name": "node-1"},
            "spec": {
                "taints": [
                    {"key": "node.kubernetes.io/unschedulable", "effect": "NoSchedule"}
                ]
            }
        }
        taints = m.get_problem_taints(node)
        self.assertTrue(len(taints) > 0)

    def test_notready_taint(self):
        """Detect node.kubernetes.io/not-ready taint."""
        node = {
            "metadata": {"name": "node-1"},
            "spec": {
                "taints": [
                    {"key": "node.kubernetes.io/not-ready", "effect": "NoSchedule"}
                ]
            }
        }
        taints = m.get_problem_taints(node)
        self.assertTrue(len(taints) > 0)

    def test_no_problem_taints(self):
        """Node without problem taints."""
        node = {
            "metadata": {"name": "node-1"},
            "spec": {
                "taints": [
                    {"key": "app", "value": "web", "effect": "NoSchedule"}
                ]
            }
        }
        taints = m.get_problem_taints(node)
        self.assertEqual(len(taints), 0)


class TestAnalyzeNode(unittest.TestCase):
    """Test full analysis."""

    def test_analyze_returns_diagnosis(self):
        """analyze_node returns complete diagnosis."""
        node = {
            "metadata": {"name": "node-1"},
            "status": {
                "conditions": [
                    {"type": "Ready", "status": "False", "reason": "KubeletNotReady"}
                ]
            }
        }
        result = m.analyze_node(node)
        self.assertIn("node", result)
        self.assertIn("issue", result)
        self.assertIn("recommendations", result)


if __name__ == "__main__":
    unittest.main()
