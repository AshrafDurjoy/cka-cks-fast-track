#!/usr/bin/env python3
"""Unit tests for Static Pod troubleshooter."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import static_pod_troubleshooter as m


class TestManifestPath(unittest.TestCase):
    """Test manifest path resolution."""

    def test_default_path(self):
        """Default static pod path."""
        path = m.get_static_pod_path()
        self.assertEqual(path, "/etc/kubernetes/manifests")

    def test_control_plane_pods(self):
        """Control plane static pods."""
        pods = m.get_control_plane_pods()
        self.assertIn("kube-apiserver", pods)
        self.assertIn("kube-controller-manager", pods)
        self.assertIn("kube-scheduler", pods)
        self.assertIn("etcd", pods)


class TestYAMLValidation(unittest.TestCase):
    """Test YAML validation."""

    def test_valid_yaml(self):
        """Validate valid YAML."""
        yaml_content = "apiVersion: v1\nkind: Pod\n"
        result = m.validate_yaml_syntax(yaml_content)
        self.assertTrue(result["valid"])

    def test_invalid_yaml(self):
        """Detect invalid YAML."""
        yaml_content = "apiVersion: v1\n  bad indent"
        result = m.validate_yaml_syntax(yaml_content)
        self.assertFalse(result["valid"])


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_missing_manifest(self):
        """Diagnose missing manifest."""
        diag = m.diagnose_static_pod_issue("file not found")
        self.assertEqual(diag["issue"], "missing_manifest")

    def test_yaml_error(self):
        """Diagnose YAML error."""
        diag = m.diagnose_static_pod_issue("yaml scan error")
        self.assertEqual(diag["issue"], "yaml_syntax")

    def test_image_error(self):
        """Diagnose image pull error."""
        diag = m.diagnose_static_pod_issue("failed to pull image")
        self.assertEqual(diag["issue"], "image_pull")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_missing_recommendations(self):
        """Recommendations for missing manifest."""
        diag = {"issue": "missing_manifest"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("manifest" in r.lower() for r in recs))


if __name__ == "__main__":
    unittest.main()
