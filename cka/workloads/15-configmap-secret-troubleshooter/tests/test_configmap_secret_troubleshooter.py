#!/usr/bin/env python3
"""Unit tests for ConfigMap/Secret troubleshooter."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import configmap_secret_troubleshooter as m


class TestMountTypes(unittest.TestCase):
    """Test mount type identification."""

    def test_volume_mount(self):
        """Identify volume mount."""
        spec = {"volumes": [{"configMap": {"name": "cm"}}]}
        result = m.get_mount_type(spec, "cm", "configmap")
        self.assertEqual(result, "volume")

    def test_env_from(self):
        """Identify envFrom."""
        spec = {"containers": [{"envFrom": [{"configMapRef": {"name": "cm"}}]}]}
        result = m.get_mount_type(spec, "cm", "configmap")
        self.assertEqual(result, "envFrom")


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_not_found(self):
        """Diagnose not found."""
        diag = m.diagnose_config_issue("configmap not found")
        self.assertEqual(diag["issue"], "not_found")

    def test_key_not_found(self):
        """Diagnose key not found."""
        diag = m.diagnose_config_issue("key app.conf not found")
        self.assertEqual(diag["issue"], "key_not_found")

    def test_permission_error(self):
        """Diagnose permission error."""
        diag = m.diagnose_config_issue("secrets is forbidden")
        self.assertEqual(diag["issue"], "permission_denied")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_not_found_recommendations(self):
        """Recommendations for not found."""
        diag = {"issue": "not_found", "resource_type": "configmap"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("configmap" in r.lower() for r in recs))


if __name__ == "__main__":
    unittest.main()
