#!/usr/bin/env python3
"""
Unit tests for pending_analyzer.py

Tests first, following project conventions.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import pending_analyzer as m


class TestParsePodSpec(unittest.TestCase):
    """Tests for pod spec parsing."""

    def test_parse_basic_pod(self):
        """Parse basic pod spec."""
        pod = {
            "metadata": {"name": "web", "namespace": "default"},
            "spec": {
                "containers": [
                    {"name": "app", "resources": {"requests": {"cpu": "100m", "memory": "128Mi"}}}
                ]
            },
            "status": {"phase": "Pending"},
        }
        info = m.parse_pod_spec(pod)
        self.assertEqual(info["name"], "web")
        self.assertEqual(info["phase"], "Pending")
        self.assertEqual(info["cpu_request"], 0.1)

    def test_parse_pod_with_node_selector(self):
        """Parse pod with node selector."""
        pod = {
            "metadata": {"name": "gpu-pod", "namespace": "ml"},
            "spec": {
                "nodeSelector": {"accelerator": "nvidia-a100"},
                "containers": [{"name": "train"}],
            },
            "status": {"phase": "Pending"},
        }
        info = m.parse_pod_spec(pod)
        self.assertEqual(info["node_selector"], {"accelerator": "nvidia-a100"})


class TestAnalyzeSchedulingEvent(unittest.TestCase):
    """Tests for scheduling event analysis."""

    def test_insufficient_cpu(self):
        """Detect insufficient CPU from event."""
        event = {
            "reason": "FailedScheduling",
            "message": "0/3 nodes are available: 3 Insufficient cpu.",
        }
        result = m.analyze_scheduling_event(event)
        self.assertEqual(result["reason"], "insufficient_resources")
        self.assertIn("cpu", result["detail"].lower())

    def test_insufficient_memory(self):
        """Detect insufficient memory from event."""
        event = {
            "reason": "FailedScheduling",
            "message": "0/5 nodes are available: 5 Insufficient memory.",
        }
        result = m.analyze_scheduling_event(event)
        self.assertEqual(result["reason"], "insufficient_resources")
        self.assertIn("memory", result["detail"].lower())

    def test_node_selector_mismatch(self):
        """Detect node selector mismatch from event."""
        event = {
            "reason": "FailedScheduling",
            "message": "0/3 nodes are available: 3 node(s) didn't match Pod's node selector.",
        }
        result = m.analyze_scheduling_event(event)
        self.assertEqual(result["reason"], "node_selector_mismatch")

    def test_taint_toleration(self):
        """Detect taint without toleration."""
        event = {
            "reason": "FailedScheduling",
            "message": "0/3 nodes are available: 3 node(s) had taints that the pod didn't tolerate.",
        }
        result = m.analyze_scheduling_event(event)
        self.assertEqual(result["reason"], "taint_not_tolerated")

    def test_pvc_not_bound(self):
        """Detect PVC not bound."""
        event = {
            "reason": "FailedScheduling",
            "message": "persistentvolumeclaim \"data-pvc\" not found",
        }
        result = m.analyze_scheduling_event(event)
        self.assertEqual(result["reason"], "pvc_issue")


class TestDiagnoseResources(unittest.TestCase):
    """Tests for resource diagnosis."""

    def test_pod_requests_exceed_largest_node(self):
        """Pod requests exceed largest node capacity."""
        pod = {
            "spec": {
                "containers": [
                    {"resources": {"requests": {"cpu": "32", "memory": "128Gi"}}}
                ]
            }
        }
        nodes = [
            {"metadata": {"name": "node1"}, "status": {"allocatable": {"cpu": "16", "memory": "64Gi"}}},
            {"metadata": {"name": "node2"}, "status": {"allocatable": {"cpu": "8", "memory": "32Gi"}}},
        ]
        result = m.diagnose_resource_fit(pod, nodes)
        self.assertFalse(result["fits_any_node"])

    def test_pod_fits_node(self):
        """Pod fits at least one node."""
        pod = {
            "spec": {
                "containers": [
                    {"resources": {"requests": {"cpu": "1", "memory": "2Gi"}}}
                ]
            }
        }
        nodes = [
            {"metadata": {"name": "node1"}, "status": {"allocatable": {"cpu": "4", "memory": "16Gi"}}},
        ]
        result = m.diagnose_resource_fit(pod, nodes)
        self.assertTrue(result["fits_any_node"])


class TestDiagnoseNodeSelector(unittest.TestCase):
    """Tests for node selector diagnosis."""

    def test_no_matching_nodes(self):
        """No nodes match selector."""
        pod = {
            "spec": {
                "nodeSelector": {"gpu": "true"},
                "containers": [{"name": "app"}],
            }
        }
        nodes = [
            {"metadata": {"name": "node1", "labels": {"kubernetes.io/os": "linux"}}},
            {"metadata": {"name": "node2", "labels": {"kubernetes.io/os": "linux"}}},
        ]
        result = m.diagnose_node_selector(pod, nodes)
        self.assertEqual(result["matching_nodes"], 0)

    def test_matching_nodes(self):
        """Some nodes match selector."""
        pod = {
            "spec": {
                "nodeSelector": {"gpu": "true"},
                "containers": [{"name": "app"}],
            }
        }
        nodes = [
            {"metadata": {"name": "node1", "labels": {"gpu": "true"}}},
            {"metadata": {"name": "node2", "labels": {"gpu": "false"}}},
        ]
        result = m.diagnose_node_selector(pod, nodes)
        self.assertEqual(result["matching_nodes"], 1)


class TestDiagnoseTaints(unittest.TestCase):
    """Tests for taint diagnosis."""

    def test_taint_not_tolerated(self):
        """Pod doesn't tolerate node taint."""
        pod = {
            "spec": {
                "containers": [{"name": "app"}],
                # No tolerations
            }
        }
        nodes = [
            {
                "metadata": {"name": "node1"},
                "spec": {"taints": [{"key": "dedicated", "value": "gpu", "effect": "NoSchedule"}]},
            }
        ]
        result = m.diagnose_taints(pod, nodes)
        self.assertGreater(len(result["untolerated_taints"]), 0)

    def test_taint_tolerated(self):
        """Pod tolerates node taint."""
        pod = {
            "spec": {
                "containers": [{"name": "app"}],
                "tolerations": [{"key": "dedicated", "operator": "Equal", "value": "gpu", "effect": "NoSchedule"}],
            }
        }
        nodes = [
            {
                "metadata": {"name": "node1"},
                "spec": {"taints": [{"key": "dedicated", "value": "gpu", "effect": "NoSchedule"}]},
            }
        ]
        result = m.diagnose_taints(pod, nodes)
        self.assertEqual(len(result["untolerated_taints"]), 0)


class TestRecommendations(unittest.TestCase):
    """Tests for fix recommendations."""

    def test_recommend_reduce_requests(self):
        """Recommend reducing requests."""
        diagnosis = {
            "reason": "insufficient_resources",
            "detail": "cpu",
            "fits_any_node": False,
        }
        recs = m.get_recommendations(diagnosis)
        self.assertTrue(any("request" in r.lower() or "resources" in r.lower() for r in recs))

    def test_recommend_add_toleration(self):
        """Recommend adding toleration."""
        diagnosis = {
            "reason": "taint_not_tolerated",
            "untolerated_taints": [{"key": "dedicated", "value": "gpu"}],
        }
        recs = m.get_recommendations(diagnosis)
        self.assertTrue(any("toleration" in r.lower() for r in recs))

    def test_recommend_check_node_labels(self):
        """Recommend checking node labels."""
        diagnosis = {
            "reason": "node_selector_mismatch",
            "matching_nodes": 0,
        }
        recs = m.get_recommendations(diagnosis)
        self.assertTrue(any("label" in r.lower() or "selector" in r.lower() for r in recs))


class TestParseResource(unittest.TestCase):
    """Tests for resource parsing."""

    def test_parse_cpu_millicores(self):
        """Parse CPU millicores."""
        self.assertEqual(m.parse_resource("500m", "cpu"), 0.5)

    def test_parse_cpu_cores(self):
        """Parse CPU cores."""
        self.assertEqual(m.parse_resource("2", "cpu"), 2.0)

    def test_parse_memory_gi(self):
        """Parse memory in Gi."""
        self.assertEqual(m.parse_resource("2Gi", "memory"), 2 * 1024**3)

    def test_parse_memory_mi(self):
        """Parse memory in Mi."""
        self.assertEqual(m.parse_resource("512Mi", "memory"), 512 * 1024**2)


class TestAnalyzePendingPod(unittest.TestCase):
    """Tests for the main analyze function."""

    def test_analyze_returns_diagnosis(self):
        """analyze_pending_pod returns a diagnosis."""
        pod = {
            "metadata": {"name": "stuck", "namespace": "default"},
            "spec": {"containers": [{"name": "app"}]},
            "status": {"phase": "Pending"},
        }
        events = [
            {"reason": "FailedScheduling", "message": "0/3 nodes are available: 3 Insufficient cpu."}
        ]
        diagnosis = m.analyze_pending_pod(pod, events)
        self.assertIn("reason", diagnosis)
        self.assertIn("recommendations", diagnosis)


if __name__ == "__main__":
    unittest.main()
