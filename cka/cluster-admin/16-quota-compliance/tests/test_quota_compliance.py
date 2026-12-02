#!/usr/bin/env python3
"""
Unit tests for quota_compliance.py

Tests first, following project conventions.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import quota_compliance as m


class TestParseResourceValue(unittest.TestCase):
    """Tests for parse_resource_value function."""

    def test_int_cpu(self):
        """Integer CPU cores parsed correctly."""
        self.assertEqual(m.parse_resource_value("2", "cpu"), 2.0)

    def test_millicpu(self):
        """Millicpu parsed correctly."""
        self.assertEqual(m.parse_resource_value("500m", "cpu"), 0.5)

    def test_memory_gi(self):
        """Gi memory parsed correctly."""
        self.assertEqual(m.parse_resource_value("2Gi", "memory"), 2 * 1024**3)

    def test_memory_mi(self):
        """Mi memory parsed correctly."""
        self.assertEqual(m.parse_resource_value("512Mi", "memory"), 512 * 1024**2)

    def test_memory_ki(self):
        """Ki memory parsed correctly."""
        self.assertEqual(m.parse_resource_value("1024Ki", "memory"), 1024 * 1024)

    def test_memory_bytes(self):
        """Plain bytes parsed correctly."""
        self.assertEqual(m.parse_resource_value("1073741824", "memory"), 1073741824)


class TestCheckLimitRange(unittest.TestCase):
    """Tests for check_limitrange function."""

    def test_valid_limitrange(self):
        """Valid LimitRange passes all checks."""
        lr = {
            "metadata": {"name": "limits", "namespace": "default"},
            "spec": {
                "limits": [
                    {
                        "type": "Container",
                        "default": {"cpu": "500m", "memory": "512Mi"},
                        "defaultRequest": {"cpu": "100m", "memory": "128Mi"},
                        "max": {"cpu": "2", "memory": "2Gi"},
                        "min": {"cpu": "50m", "memory": "64Mi"},
                    }
                ]
            },
        }
        findings = m.check_limitrange(lr)
        errors = [f for f in findings if f["severity"] == "error"]
        self.assertEqual(len(errors), 0)

    def test_no_default_flagged(self):
        """Missing default is flagged."""
        lr = {
            "metadata": {"name": "no-defaults", "namespace": "default"},
            "spec": {
                "limits": [
                    {
                        "type": "Container",
                        "max": {"cpu": "2", "memory": "2Gi"},
                    }
                ]
            },
        }
        findings = m.check_limitrange(lr)
        self.assertTrue(any("default" in f["issue"].lower() for f in findings))

    def test_min_exceeds_default(self):
        """Min exceeding default is flagged."""
        lr = {
            "metadata": {"name": "bad-min", "namespace": "default"},
            "spec": {
                "limits": [
                    {
                        "type": "Container",
                        "default": {"cpu": "100m"},
                        "min": {"cpu": "200m"},
                    }
                ]
            },
        }
        findings = m.check_limitrange(lr)
        self.assertTrue(any("min" in f["issue"].lower() for f in findings))


class TestCheckResourceQuota(unittest.TestCase):
    """Tests for check_resourcequota function."""

    def test_valid_quota(self):
        """Valid ResourceQuota passes all checks."""
        rq = {
            "metadata": {"name": "quota", "namespace": "default"},
            "spec": {
                "hard": {
                    "requests.cpu": "10",
                    "requests.memory": "20Gi",
                    "limits.cpu": "20",
                    "limits.memory": "40Gi",
                }
            },
            "status": {
                "hard": {"requests.cpu": "10", "requests.memory": "20Gi"},
                "used": {"requests.cpu": "5", "requests.memory": "10Gi"},
            },
        }
        findings = m.check_resourcequota(rq)
        errors = [f for f in findings if f["severity"] == "error"]
        self.assertEqual(len(errors), 0)

    def test_high_usage_warning(self):
        """High usage (>80%) triggers warning."""
        rq = {
            "metadata": {"name": "almost-full", "namespace": "default"},
            "spec": {"hard": {"requests.cpu": "10"}},
            "status": {"hard": {"requests.cpu": "10"}, "used": {"requests.cpu": "9"}},
        }
        findings = m.check_resourcequota(rq)
        warnings = [f for f in findings if f["severity"] == "warning"]
        self.assertTrue(len(warnings) > 0)

    def test_quota_exceeded_error(self):
        """Quota exceeded triggers error."""
        rq = {
            "metadata": {"name": "exceeded", "namespace": "default"},
            "spec": {"hard": {"requests.cpu": "10"}},
            "status": {"hard": {"requests.cpu": "10"}, "used": {"requests.cpu": "11"}},
        }
        findings = m.check_resourcequota(rq)
        errors = [f for f in findings if f["severity"] == "error"]
        self.assertTrue(len(errors) > 0)


class TestQuotaLimitRangeAlignment(unittest.TestCase):
    """Tests for check_quota_limitrange_alignment function."""

    def test_aligned_config(self):
        """Aligned quota and LimitRange passes."""
        lr = {
            "metadata": {"name": "limits", "namespace": "default"},
            "spec": {
                "limits": [
                    {
                        "type": "Container",
                        "default": {"cpu": "500m", "memory": "512Mi"},
                        "max": {"cpu": "2", "memory": "2Gi"},
                    }
                ]
            },
        }
        rq = {
            "metadata": {"name": "quota", "namespace": "default"},
            "spec": {
                "hard": {
                    "requests.cpu": "10",
                    "limits.cpu": "20",
                }
            },
        }
        findings = m.check_quota_limitrange_alignment(rq, lr)
        errors = [f for f in findings if f["severity"] == "error"]
        self.assertEqual(len(errors), 0)

    def test_quota_without_limitrange(self):
        """Quota without LimitRange is flagged."""
        rq = {
            "metadata": {"name": "quota", "namespace": "default"},
            "spec": {"hard": {"requests.cpu": "10"}},
        }
        findings = m.check_quota_limitrange_alignment(rq, None)
        self.assertTrue(any("limitrange" in f["issue"].lower() for f in findings))


class TestPodCompliance(unittest.TestCase):
    """Tests for check_pod_compliance function."""

    def test_compliant_pod(self):
        """Pod within limits passes."""
        pod = {
            "metadata": {"name": "good-pod", "namespace": "default"},
            "spec": {
                "containers": [
                    {
                        "name": "app",
                        "resources": {
                            "requests": {"cpu": "100m", "memory": "128Mi"},
                            "limits": {"cpu": "500m", "memory": "512Mi"},
                        },
                    }
                ]
            },
        }
        lr = {
            "spec": {
                "limits": [
                    {
                        "type": "Container",
                        "max": {"cpu": "2", "memory": "2Gi"},
                        "min": {"cpu": "50m", "memory": "64Mi"},
                    }
                ]
            }
        }
        findings = m.check_pod_compliance(pod, lr)
        errors = [f for f in findings if f["severity"] == "error"]
        self.assertEqual(len(errors), 0)

    def test_pod_exceeds_max(self):
        """Pod exceeding max is flagged."""
        pod = {
            "metadata": {"name": "big-pod", "namespace": "default"},
            "spec": {
                "containers": [
                    {
                        "name": "app",
                        "resources": {
                            "limits": {"cpu": "10", "memory": "10Gi"},
                        },
                    }
                ]
            },
        }
        lr = {
            "spec": {
                "limits": [{"type": "Container", "max": {"cpu": "2", "memory": "2Gi"}}]
            }
        }
        findings = m.check_pod_compliance(pod, lr)
        errors = [f for f in findings if f["severity"] == "error"]
        self.assertTrue(len(errors) > 0)

    def test_pod_no_resources(self):
        """Pod without resources is flagged when LimitRange has no defaults."""
        pod = {
            "metadata": {"name": "no-resources", "namespace": "default"},
            "spec": {"containers": [{"name": "app"}]},
        }
        lr = {
            "spec": {
                "limits": [{"type": "Container", "max": {"cpu": "2"}}]  # No default
            }
        }
        findings = m.check_pod_compliance(pod, lr)
        self.assertTrue(any("resources" in f["issue"].lower() for f in findings))


class TestNamespaceCompliance(unittest.TestCase):
    """Tests for check_namespace_compliance function."""

    def test_compliant_namespace(self):
        """Namespace with quota and LimitRange is compliant."""
        result = m.check_namespace_compliance(
            namespace="default",
            quota={
                "metadata": {"name": "quota", "namespace": "default"},
                "spec": {"hard": {"requests.cpu": "10"}},
                "status": {"hard": {"requests.cpu": "10"}, "used": {"requests.cpu": "1"}},
            },
            limitrange={
                "metadata": {"name": "limits", "namespace": "default"},
                "spec": {"limits": [{"type": "Container", "default": {"cpu": "500m"}}]},
            },
        )
        self.assertTrue(result["compliant"])

    def test_namespace_no_quota(self):
        """Namespace without quota is not compliant."""
        result = m.check_namespace_compliance("default", None, None)
        self.assertFalse(result["compliant"])


class TestLimitToRequestRatio(unittest.TestCase):
    """Tests for limit-to-request ratio checks."""

    def test_ratio_within_limit(self):
        """Ratio within maxLimitRequestRatio passes."""
        lr = {
            "metadata": {"name": "limits", "namespace": "default"},
            "spec": {
                "limits": [
                    {"type": "Container", "maxLimitRequestRatio": {"cpu": "10"}}
                ]
            },
        }
        pod = {
            "metadata": {"name": "pod", "namespace": "default"},
            "spec": {
                "containers": [
                    {
                        "name": "app",
                        "resources": {
                            "requests": {"cpu": "100m"},
                            "limits": {"cpu": "500m"},  # 5:1 ratio
                        },
                    }
                ]
            },
        }
        findings = m.check_pod_compliance(pod, lr)
        ratio_errors = [f for f in findings if "ratio" in f.get("issue", "").lower()]
        self.assertEqual(len(ratio_errors), 0)

    def test_ratio_exceeds_limit(self):
        """Ratio exceeding maxLimitRequestRatio is flagged."""
        lr = {
            "metadata": {"name": "limits", "namespace": "default"},
            "spec": {
                "limits": [{"type": "Container", "maxLimitRequestRatio": {"cpu": "2"}}]
            },
        }
        pod = {
            "metadata": {"name": "pod", "namespace": "default"},
            "spec": {
                "containers": [
                    {
                        "name": "app",
                        "resources": {
                            "requests": {"cpu": "100m"},
                            "limits": {"cpu": "1"},  # 10:1 ratio
                        },
                    }
                ]
            },
        }
        findings = m.check_pod_compliance(pod, lr)
        ratio_errors = [f for f in findings if "ratio" in f.get("issue", "").lower()]
        self.assertTrue(len(ratio_errors) > 0)


if __name__ == "__main__":
    unittest.main()
