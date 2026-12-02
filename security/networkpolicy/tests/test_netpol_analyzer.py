#!/usr/bin/env python3
"""
Unit tests for netpol_analyzer.py

Tests first, following project conventions.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import netpol_analyzer as m


class TestPodSelector(unittest.TestCase):
    """Tests for pod selector matching."""

    def test_empty_selector_matches_all(self):
        """Empty podSelector matches all pods in namespace."""
        policy = {
            "metadata": {"namespace": "default"},
            "spec": {"podSelector": {}},
        }
        pod = {"metadata": {"namespace": "default", "labels": {"app": "web"}}}
        self.assertTrue(m.policy_selects_pod(policy, pod))

    def test_label_selector_matches(self):
        """Label selector matches pod with matching labels."""
        policy = {
            "metadata": {"namespace": "default"},
            "spec": {"podSelector": {"matchLabels": {"app": "web"}}},
        }
        pod = {"metadata": {"namespace": "default", "labels": {"app": "web", "env": "prod"}}}
        self.assertTrue(m.policy_selects_pod(policy, pod))

    def test_label_selector_no_match(self):
        """Label selector does not match pod without labels."""
        policy = {
            "metadata": {"namespace": "default"},
            "spec": {"podSelector": {"matchLabels": {"app": "web"}}},
        }
        pod = {"metadata": {"namespace": "default", "labels": {"app": "api"}}}
        self.assertFalse(m.policy_selects_pod(policy, pod))

    def test_different_namespace_no_match(self):
        """Policy does not select pod in different namespace."""
        policy = {
            "metadata": {"namespace": "default"},
            "spec": {"podSelector": {}},
        }
        pod = {"metadata": {"namespace": "other", "labels": {}}}
        self.assertFalse(m.policy_selects_pod(policy, pod))


class TestPolicyTypeDetection(unittest.TestCase):
    """Tests for detecting ingress/egress policy types."""

    def test_ingress_only(self):
        """Policy with only ingress rules."""
        policy = {
            "spec": {
                "podSelector": {},
                "policyTypes": ["Ingress"],
                "ingress": [{}],
            }
        }
        self.assertTrue(m.is_ingress_policy(policy))
        self.assertFalse(m.is_egress_policy(policy))

    def test_egress_only(self):
        """Policy with only egress rules."""
        policy = {
            "spec": {
                "podSelector": {},
                "policyTypes": ["Egress"],
                "egress": [{}],
            }
        }
        self.assertFalse(m.is_ingress_policy(policy))
        self.assertTrue(m.is_egress_policy(policy))

    def test_both_directions(self):
        """Policy with both ingress and egress."""
        policy = {
            "spec": {
                "podSelector": {},
                "policyTypes": ["Ingress", "Egress"],
                "ingress": [{}],
                "egress": [{}],
            }
        }
        self.assertTrue(m.is_ingress_policy(policy))
        self.assertTrue(m.is_egress_policy(policy))


class TestDefaultDenyDetection(unittest.TestCase):
    """Tests for detecting default deny policies."""

    def test_default_deny_ingress(self):
        """Empty podSelector with Ingress type and no rules is default deny."""
        policy = {
            "metadata": {"name": "deny-all", "namespace": "default"},
            "spec": {"podSelector": {}, "policyTypes": ["Ingress"]},
        }
        self.assertTrue(m.is_default_deny_ingress(policy))

    def test_default_deny_egress(self):
        """Empty podSelector with Egress type and no rules is default deny."""
        policy = {
            "metadata": {"name": "deny-all", "namespace": "default"},
            "spec": {"podSelector": {}, "policyTypes": ["Egress"]},
        }
        self.assertTrue(m.is_default_deny_egress(policy))

    def test_not_default_deny_with_rules(self):
        """Policy with rules is not default deny."""
        policy = {
            "metadata": {"name": "allow-web", "namespace": "default"},
            "spec": {
                "podSelector": {},
                "policyTypes": ["Ingress"],
                "ingress": [{"from": [{"podSelector": {"matchLabels": {"app": "api"}}}]}],
            },
        }
        self.assertFalse(m.is_default_deny_ingress(policy))


class TestDNSCheck(unittest.TestCase):
    """Tests for DNS egress rule detection."""

    def test_dns_allowed(self):
        """Policy allows DNS traffic to kube-system."""
        policy = {
            "spec": {
                "egress": [
                    {
                        "to": [{"namespaceSelector": {"matchLabels": {"kubernetes.io/metadata.name": "kube-system"}}}],
                        "ports": [{"protocol": "UDP", "port": 53}],
                    }
                ]
            }
        }
        self.assertTrue(m.allows_dns_egress(policy))

    def test_dns_not_allowed(self):
        """Policy without DNS rule."""
        policy = {
            "spec": {
                "egress": [
                    {"to": [{"podSelector": {}}], "ports": [{"port": 80}]}
                ]
            }
        }
        self.assertFalse(m.allows_dns_egress(policy))


class TestFindBlockedTraffic(unittest.TestCase):
    """Tests for finding blocked traffic."""

    def test_ingress_blocked(self):
        """Identify pod with blocked ingress."""
        policies = [
            {
                "metadata": {"name": "deny-all", "namespace": "default"},
                "spec": {"podSelector": {}, "policyTypes": ["Ingress"]},
            }
        ]
        pod = {"metadata": {"name": "web", "namespace": "default", "labels": {}}}
        result = m.analyze_pod_isolation(pod, policies)
        self.assertTrue(result["ingress_isolated"])

    def test_egress_blocked(self):
        """Identify pod with blocked egress."""
        policies = [
            {
                "metadata": {"name": "deny-all", "namespace": "default"},
                "spec": {"podSelector": {}, "policyTypes": ["Egress"]},
            }
        ]
        pod = {"metadata": {"name": "web", "namespace": "default", "labels": {}}}
        result = m.analyze_pod_isolation(pod, policies)
        self.assertTrue(result["egress_isolated"])

    def test_no_policy_no_isolation(self):
        """Pod without policies is not isolated."""
        policies = []
        pod = {"metadata": {"name": "web", "namespace": "default", "labels": {}}}
        result = m.analyze_pod_isolation(pod, policies)
        self.assertFalse(result["ingress_isolated"])
        self.assertFalse(result["egress_isolated"])


class TestPolicyIssues(unittest.TestCase):
    """Tests for detecting policy issues."""

    def test_egress_without_dns_flagged(self):
        """Egress policy without DNS rule is flagged."""
        policy = {
            "metadata": {"name": "egress-no-dns", "namespace": "default"},
            "spec": {
                "podSelector": {},
                "policyTypes": ["Egress"],
                "egress": [{"to": [{"podSelector": {}}], "ports": [{"port": 80}]}],
            },
        }
        issues = m.check_policy_issues(policy)
        self.assertTrue(any("dns" in i["issue"].lower() for i in issues))

    def test_valid_policy_no_issues(self):
        """Valid policy has no issues."""
        policy = {
            "metadata": {"name": "allow-web", "namespace": "default"},
            "spec": {
                "podSelector": {"matchLabels": {"app": "web"}},
                "policyTypes": ["Ingress"],
                "ingress": [{"from": [{"podSelector": {}}], "ports": [{"port": 80}]}],
            },
        }
        issues = m.check_policy_issues(policy)
        # No critical issues expected
        errors = [i for i in issues if i["severity"] == "error"]
        self.assertEqual(len(errors), 0)


class TestPortMatching(unittest.TestCase):
    """Tests for port matching logic."""

    def test_port_matches(self):
        """Exact port match."""
        rule_ports = [{"port": 80, "protocol": "TCP"}]
        self.assertTrue(m.port_matches(80, "TCP", rule_ports))

    def test_port_range_matches(self):
        """Port within range matches."""
        rule_ports = [{"port": 8000, "endPort": 8100, "protocol": "TCP"}]
        self.assertTrue(m.port_matches(8050, "TCP", rule_ports))

    def test_port_no_match(self):
        """Non-matching port."""
        rule_ports = [{"port": 80, "protocol": "TCP"}]
        self.assertFalse(m.port_matches(443, "TCP", rule_ports))

    def test_empty_ports_matches_all(self):
        """Empty ports list matches all."""
        rule_ports = []
        self.assertTrue(m.port_matches(8080, "TCP", rule_ports))


class TestNamespaceSelector(unittest.TestCase):
    """Tests for namespace selector matching."""

    def test_namespace_selector_matches(self):
        """Namespace selector matches labeled namespace."""
        selector = {"matchLabels": {"env": "prod"}}
        namespace = {"metadata": {"name": "prod", "labels": {"env": "prod"}}}
        self.assertTrue(m.namespace_selector_matches(selector, namespace))

    def test_empty_namespace_selector_matches_all(self):
        """Empty namespace selector matches all namespaces."""
        selector = {}
        namespace = {"metadata": {"name": "any", "labels": {}}}
        self.assertTrue(m.namespace_selector_matches(selector, namespace))


class TestAnalyzePolicies(unittest.TestCase):
    """Tests for the main analyze_policies function."""

    def test_analyze_returns_summary(self):
        """analyze_policies returns a summary."""
        policies = [
            {
                "metadata": {"name": "deny-ingress", "namespace": "default"},
                "spec": {"podSelector": {}, "policyTypes": ["Ingress"]},
            },
            {
                "metadata": {"name": "allow-web", "namespace": "default"},
                "spec": {
                    "podSelector": {"matchLabels": {"app": "web"}},
                    "policyTypes": ["Ingress"],
                    "ingress": [{}],
                },
            },
        ]
        summary = m.analyze_policies(policies)
        self.assertIn("total", summary)
        self.assertIn("default_deny", summary)
        self.assertEqual(summary["total"], 2)


if __name__ == "__main__":
    unittest.main()
