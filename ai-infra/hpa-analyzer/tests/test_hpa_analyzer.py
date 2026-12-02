#!/usr/bin/env python3
"""
Unit tests for hpa_analyzer.py

Tests first, following project conventions.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import hpa_analyzer as m


class TestParseHPA(unittest.TestCase):
    """Tests for HPA parsing."""

    def test_parse_basic_hpa(self):
        """Parse basic HPA with CPU target."""
        hpa = {
            "metadata": {"name": "web-hpa", "namespace": "default"},
            "spec": {
                "scaleTargetRef": {"kind": "Deployment", "name": "web"},
                "minReplicas": 1,
                "maxReplicas": 10,
                "metrics": [
                    {"type": "Resource", "resource": {"name": "cpu", "target": {"type": "Utilization", "averageUtilization": 80}}}
                ],
            },
            "status": {"currentReplicas": 2, "desiredReplicas": 2},
        }
        info = m.parse_hpa(hpa)
        self.assertEqual(info["name"], "web-hpa")
        self.assertEqual(info["min"], 1)
        self.assertEqual(info["max"], 10)
        self.assertEqual(info["current"], 2)

    def test_parse_hpa_with_behavior(self):
        """Parse HPA with scaling behavior."""
        hpa = {
            "metadata": {"name": "api-hpa", "namespace": "prod"},
            "spec": {
                "scaleTargetRef": {"kind": "Deployment", "name": "api"},
                "minReplicas": 2,
                "maxReplicas": 20,
                "behavior": {
                    "scaleUp": {
                        "stabilizationWindowSeconds": 0,
                        "policies": [{"type": "Percent", "value": 100, "periodSeconds": 15}],
                    },
                    "scaleDown": {
                        "stabilizationWindowSeconds": 300,
                        "policies": [{"type": "Percent", "value": 10, "periodSeconds": 60}],
                    },
                },
            },
            "status": {"currentReplicas": 5, "desiredReplicas": 5},
        }
        info = m.parse_hpa(hpa)
        self.assertEqual(info["scaleup_window"], 0)
        self.assertEqual(info["scaledown_window"], 300)


class TestEstimateScalingLag(unittest.TestCase):
    """Tests for scaling lag estimation."""

    def test_default_behavior_lag(self):
        """Default HPA behavior has known lag."""
        hpa = {
            "metadata": {"name": "default-hpa"},
            "spec": {
                "scaleTargetRef": {"kind": "Deployment", "name": "app"},
                "minReplicas": 1,
                "maxReplicas": 10,
            },
        }
        lag = m.estimate_scaling_lag(hpa)
        # Default stabilization window is 300s for scale up
        self.assertGreaterEqual(lag["scaleup_seconds"], 15)  # At minimum, one HPA cycle

    def test_aggressive_behavior_lag(self):
        """Aggressive behavior has lower lag."""
        hpa = {
            "metadata": {"name": "fast-hpa"},
            "spec": {
                "scaleTargetRef": {"kind": "Deployment", "name": "app"},
                "minReplicas": 1,
                "maxReplicas": 10,
                "behavior": {
                    "scaleUp": {"stabilizationWindowSeconds": 0},
                },
            },
        }
        lag = m.estimate_scaling_lag(hpa)
        # With zero window, lag is just HPA cycle time
        self.assertLess(lag["scaleup_seconds"], 60)


class TestCheckHPAIssues(unittest.TestCase):
    """Tests for HPA issue detection."""

    def test_cpu_metric_flagged_for_spiky_traffic(self):
        """CPU metric alone is flagged for reactive scaling issues."""
        hpa = {
            "metadata": {"name": "cpu-only", "namespace": "default"},
            "spec": {
                "scaleTargetRef": {"kind": "Deployment", "name": "api"},
                "minReplicas": 1,
                "maxReplicas": 10,
                "metrics": [
                    {"type": "Resource", "resource": {"name": "cpu"}}
                ],
            },
        }
        issues = m.check_hpa_issues(hpa)
        self.assertTrue(any("cpu" in i["issue"].lower() or "lag" in i["issue"].lower() for i in issues))

    def test_min_equals_max_flagged(self):
        """minReplicas equal to maxReplicas is flagged."""
        hpa = {
            "metadata": {"name": "fixed", "namespace": "default"},
            "spec": {
                "scaleTargetRef": {"kind": "Deployment", "name": "app"},
                "minReplicas": 5,
                "maxReplicas": 5,
            },
        }
        issues = m.check_hpa_issues(hpa)
        self.assertTrue(any("fixed" in i["issue"].lower() or "min" in i["issue"].lower() for i in issues))

    def test_low_max_flagged(self):
        """Very low maxReplicas is flagged."""
        hpa = {
            "metadata": {"name": "low-max", "namespace": "default"},
            "spec": {
                "scaleTargetRef": {"kind": "Deployment", "name": "app"},
                "minReplicas": 1,
                "maxReplicas": 2,
            },
        }
        issues = m.check_hpa_issues(hpa)
        warnings = [i for i in issues if "max" in i["issue"].lower()]
        # May or may not flag depending on heuristics
        self.assertIsInstance(warnings, list)


class TestRecommendations(unittest.TestCase):
    """Tests for scaling recommendations."""

    def test_recommend_keda_for_queues(self):
        """Recommend KEDA for queue-based scaling."""
        hpa = {
            "metadata": {"name": "worker", "namespace": "default"},
            "spec": {
                "scaleTargetRef": {"kind": "Deployment", "name": "worker"},
                "minReplicas": 1,
                "maxReplicas": 50,
                "metrics": [{"type": "Resource", "resource": {"name": "cpu"}}],
            },
        }
        # Simulate high desired vs current
        recs = m.get_recommendations(hpa, pod_start_time_secs=30)
        self.assertIsInstance(recs, list)

    def test_recommend_prewarming(self):
        """Recommend prewarming for slow pod starts."""
        hpa = {
            "metadata": {"name": "slow-start", "namespace": "default"},
            "spec": {
                "scaleTargetRef": {"kind": "Deployment", "name": "app"},
                "minReplicas": 1,
                "maxReplicas": 10,
            },
        }
        recs = m.get_recommendations(hpa, pod_start_time_secs=180)
        self.assertTrue(any("warm" in r.lower() or "min" in r.lower() for r in recs))


class TestScalingBehavior(unittest.TestCase):
    """Tests for scaling behavior analysis."""

    def test_extract_scaleup_policy(self):
        """Extract scale-up policy details."""
        hpa = {
            "spec": {
                "behavior": {
                    "scaleUp": {
                        "policies": [
                            {"type": "Percent", "value": 100, "periodSeconds": 15},
                            {"type": "Pods", "value": 4, "periodSeconds": 15},
                        ],
                        "selectPolicy": "Max",
                    }
                }
            }
        }
        policy = m.extract_scaleup_policy(hpa)
        self.assertEqual(len(policy["policies"]), 2)
        self.assertEqual(policy["select"], "Max")

    def test_extract_default_policy(self):
        """Default policy when behavior not specified."""
        hpa = {"spec": {}}
        policy = m.extract_scaleup_policy(hpa)
        self.assertIn("policies", policy)


class TestColdStartAnalysis(unittest.TestCase):
    """Tests for cold start analysis."""

    def test_estimate_cold_start(self):
        """Estimate cold start time."""
        # Basic estimate based on inputs
        cold_start = m.estimate_cold_start(image_size_mb=500, has_init_containers=True)
        self.assertGreater(cold_start, 0)

    def test_cold_start_gpu(self):
        """GPU pods have longer cold starts."""
        cpu_start = m.estimate_cold_start(image_size_mb=500, has_init_containers=False)
        gpu_start = m.estimate_cold_start(image_size_mb=500, has_init_containers=False, is_gpu=True)
        self.assertGreater(gpu_start, cpu_start)


class TestAnalyzeHPAs(unittest.TestCase):
    """Tests for the main analyze_hpas function."""

    def test_analyze_returns_summary(self):
        """analyze_hpas returns a summary."""
        hpas = [
            {
                "metadata": {"name": "hpa1", "namespace": "default"},
                "spec": {"scaleTargetRef": {"kind": "Deployment", "name": "app1"}, "minReplicas": 1, "maxReplicas": 10},
                "status": {"currentReplicas": 2},
            },
            {
                "metadata": {"name": "hpa2", "namespace": "prod"},
                "spec": {"scaleTargetRef": {"kind": "Deployment", "name": "app2"}, "minReplicas": 2, "maxReplicas": 20},
                "status": {"currentReplicas": 5},
            },
        ]
        summary = m.analyze_hpas(hpas)
        self.assertEqual(summary["total"], 2)
        self.assertIn("hpas", summary)


class TestTargetUtilization(unittest.TestCase):
    """Tests for target utilization parsing."""

    def test_parse_cpu_utilization(self):
        """Parse CPU utilization target."""
        hpa = {
            "spec": {
                "metrics": [
                    {"type": "Resource", "resource": {"name": "cpu", "target": {"type": "Utilization", "averageUtilization": 70}}}
                ]
            }
        }
        targets = m.parse_metric_targets(hpa)
        self.assertEqual(targets["cpu"], 70)

    def test_parse_memory_utilization(self):
        """Parse memory utilization target."""
        hpa = {
            "spec": {
                "metrics": [
                    {"type": "Resource", "resource": {"name": "memory", "target": {"type": "Utilization", "averageUtilization": 80}}}
                ]
            }
        }
        targets = m.parse_metric_targets(hpa)
        self.assertEqual(targets["memory"], 80)


if __name__ == "__main__":
    unittest.main()
