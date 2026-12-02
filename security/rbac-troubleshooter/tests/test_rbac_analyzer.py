#!/usr/bin/env python3
"""Unit tests for RBAC troubleshooter."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import rbac_analyzer as m


class TestSubjectParsing(unittest.TestCase):
    """Test subject parsing."""

    def test_parse_user(self):
        """Parse user subject."""
        subject = {"kind": "User", "name": "alice"}
        result = m.parse_subject(subject)
        self.assertEqual(result["kind"], "User")
        self.assertEqual(result["name"], "alice")

    def test_parse_serviceaccount(self):
        """Parse ServiceAccount subject."""
        subject = {
            "kind": "ServiceAccount",
            "name": "default",
            "namespace": "kube-system"
        }
        result = m.parse_subject(subject)
        self.assertEqual(result["kind"], "ServiceAccount")
        self.assertEqual(result["full_name"], "system:serviceaccount:kube-system:default")

    def test_parse_group(self):
        """Parse group subject."""
        subject = {"kind": "Group", "name": "developers"}
        result = m.parse_subject(subject)
        self.assertEqual(result["kind"], "Group")


class TestRoleAnalysis(unittest.TestCase):
    """Test role rule analysis."""

    def test_role_allows_verb(self):
        """Check if role allows specific verb."""
        role = {
            "rules": [{
                "apiGroups": [""],
                "resources": ["pods"],
                "verbs": ["get", "list", "watch"]
            }]
        }
        self.assertTrue(m.role_allows(role, "", "pods", "get"))
        self.assertTrue(m.role_allows(role, "", "pods", "list"))
        self.assertFalse(m.role_allows(role, "", "pods", "delete"))

    def test_role_wildcard_verb(self):
        """Wildcard verb allows everything."""
        role = {
            "rules": [{
                "apiGroups": [""],
                "resources": ["pods"],
                "verbs": ["*"]
            }]
        }
        self.assertTrue(m.role_allows(role, "", "pods", "delete"))

    def test_role_wildcard_resource(self):
        """Wildcard resource allows everything."""
        role = {
            "rules": [{
                "apiGroups": [""],
                "resources": ["*"],
                "verbs": ["get"]
            }]
        }
        self.assertTrue(m.role_allows(role, "", "pods", "get"))
        self.assertTrue(m.role_allows(role, "", "secrets", "get"))

    def test_role_different_apigroup(self):
        """Different apiGroup doesn't match."""
        role = {
            "rules": [{
                "apiGroups": ["apps"],
                "resources": ["deployments"],
                "verbs": ["get"]
            }]
        }
        self.assertTrue(m.role_allows(role, "apps", "deployments", "get"))
        self.assertFalse(m.role_allows(role, "", "deployments", "get"))


class TestBindingAnalysis(unittest.TestCase):
    """Test binding analysis."""

    def test_binding_matches_user(self):
        """Binding matches user."""
        binding = {
            "subjects": [{"kind": "User", "name": "alice"}],
            "roleRef": {"kind": "Role", "name": "pod-reader"}
        }
        self.assertTrue(m.binding_matches_subject(binding, "User", "alice", None))
        self.assertFalse(m.binding_matches_subject(binding, "User", "bob", None))

    def test_binding_matches_serviceaccount(self):
        """Binding matches ServiceAccount."""
        binding = {
            "subjects": [{
                "kind": "ServiceAccount",
                "name": "default",
                "namespace": "default"
            }],
            "roleRef": {"kind": "Role", "name": "pod-reader"}
        }
        self.assertTrue(m.binding_matches_subject(binding, "ServiceAccount", "default", "default"))
        self.assertFalse(m.binding_matches_subject(binding, "ServiceAccount", "default", "kube-system"))


class TestCanICheck(unittest.TestCase):
    """Test can-i style permission checks."""

    def test_check_allowed(self):
        """Check allowed action."""
        roles = [{
            "metadata": {"name": "pod-reader", "namespace": "default"},
            "rules": [{
                "apiGroups": [""],
                "resources": ["pods"],
                "verbs": ["get", "list"]
            }]
        }]
        bindings = [{
            "metadata": {"namespace": "default"},
            "subjects": [{"kind": "User", "name": "alice"}],
            "roleRef": {"kind": "Role", "name": "pod-reader"}
        }]
        result = m.check_permission(
            roles, bindings, [],
            "User", "alice", None,
            "", "pods", "get", "default"
        )
        self.assertTrue(result["allowed"])

    def test_check_denied(self):
        """Check denied action."""
        roles = [{
            "metadata": {"name": "pod-reader", "namespace": "default"},
            "rules": [{
                "apiGroups": [""],
                "resources": ["pods"],
                "verbs": ["get", "list"]
            }]
        }]
        bindings = [{
            "metadata": {"namespace": "default"},
            "subjects": [{"kind": "User", "name": "alice"}],
            "roleRef": {"kind": "Role", "name": "pod-reader"}
        }]
        result = m.check_permission(
            roles, bindings, [],
            "User", "alice", None,
            "", "pods", "delete", "default"
        )
        self.assertFalse(result["allowed"])


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_diagnose_no_binding(self):
        """Diagnose no binding found."""
        result = m.diagnose_forbidden(
            "User", "alice", None,
            "", "pods", "get", "default",
            [], [], []
        )
        self.assertEqual(result["issue"], "no_binding")

    def test_diagnose_insufficient_verbs(self):
        """Diagnose insufficient verbs."""
        roles = [{
            "metadata": {"name": "pod-reader", "namespace": "default"},
            "rules": [{
                "apiGroups": [""],
                "resources": ["pods"],
                "verbs": ["get"]
            }]
        }]
        bindings = [{
            "metadata": {"namespace": "default"},
            "subjects": [{"kind": "User", "name": "alice"}],
            "roleRef": {"kind": "Role", "name": "pod-reader"}
        }]
        result = m.diagnose_forbidden(
            "User", "alice", None,
            "", "pods", "delete", "default",
            roles, bindings, []
        )
        self.assertEqual(result["issue"], "verb_not_allowed")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_no_binding_rec(self):
        """Recommendations for no binding."""
        diag = {"issue": "no_binding", "subject_kind": "ServiceAccount", "subject_name": "default", "namespace": "default"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("rolebinding" in r.lower() or "binding" in r.lower() for r in recs))

    def test_verb_not_allowed_rec(self):
        """Recommendations for verb not allowed."""
        diag = {"issue": "verb_not_allowed", "verb": "delete", "resource": "pods"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("verb" in r.lower() or "role" in r.lower() for r in recs))


if __name__ == "__main__":
    unittest.main()
