#!/usr/bin/env python3
"""Unit tests for External Secrets checker - written first (TDD)."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestEsoCheck(unittest.TestCase):
    """Test eso_check.py checker."""

    @classmethod
    def setUpClass(cls):
        import eso_check

        cls.m = eso_check

    # --- refreshInterval checks ---
    def test_no_refresh_interval_flagged(self):
        """Missing refreshInterval is flagged."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "ExternalSecret",
            "spec": {
                "secretStoreRef": {"name": "vault", "kind": "SecretStore"},
                "target": {"name": "my-secret"},
                "data": [{"secretKey": "password", "remoteRef": {"key": "db/password"}}],
            },
        }
        findings = self.m.check_external_secret(spec)
        self.assertTrue(any("refreshInterval" in f["issue"] for f in findings))

    def test_refresh_interval_present_no_flag(self):
        """refreshInterval present is not flagged."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "ExternalSecret",
            "spec": {
                "refreshInterval": "1h",
                "secretStoreRef": {"name": "vault", "kind": "SecretStore"},
                "target": {"name": "my-secret"},
                "data": [{"secretKey": "password", "remoteRef": {"key": "db/password"}}],
            },
        }
        findings = self.m.check_external_secret(spec)
        self.assertFalse(any("refreshInterval" in f["issue"] and "missing" in f["issue"].lower() for f in findings))

    def test_refresh_interval_too_long_flagged(self):
        """refreshInterval > 24h is flagged."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "ExternalSecret",
            "spec": {
                "refreshInterval": "48h",
                "secretStoreRef": {"name": "vault", "kind": "SecretStore"},
                "target": {"name": "my-secret"},
                "data": [{"secretKey": "password", "remoteRef": {"key": "db/password"}}],
            },
        }
        findings = self.m.check_external_secret(spec)
        self.assertTrue(any("long" in f["issue"].lower() for f in findings))

    # --- secretStoreRef checks ---
    def test_no_secret_store_ref_flagged(self):
        """Missing secretStoreRef is flagged."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "ExternalSecret",
            "spec": {
                "refreshInterval": "1h",
                "target": {"name": "my-secret"},
                "data": [{"secretKey": "password", "remoteRef": {"key": "db/password"}}],
            },
        }
        findings = self.m.check_external_secret(spec)
        self.assertTrue(any("secretStoreRef" in f["issue"] for f in findings))

    def test_cluster_secret_store_accepted(self):
        """ClusterSecretStore kind is accepted."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "ExternalSecret",
            "spec": {
                "refreshInterval": "1h",
                "secretStoreRef": {"name": "cluster-vault", "kind": "ClusterSecretStore"},
                "target": {"name": "my-secret"},
                "data": [{"secretKey": "password", "remoteRef": {"key": "db/password"}}],
            },
        }
        findings = self.m.check_external_secret(spec)
        self.assertFalse(any("secretStoreRef" in f["issue"] and "missing" in f["issue"].lower() for f in findings))

    # --- target checks ---
    def test_no_target_flagged(self):
        """Missing target is flagged."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "ExternalSecret",
            "spec": {
                "refreshInterval": "1h",
                "secretStoreRef": {"name": "vault", "kind": "SecretStore"},
                "data": [{"secretKey": "password", "remoteRef": {"key": "db/password"}}],
            },
        }
        findings = self.m.check_external_secret(spec)
        self.assertTrue(any("target" in f["issue"].lower() for f in findings))

    def test_creation_policy_flagged(self):
        """creationPolicy Orphan is flagged."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "ExternalSecret",
            "spec": {
                "refreshInterval": "1h",
                "secretStoreRef": {"name": "vault", "kind": "SecretStore"},
                "target": {"name": "my-secret", "creationPolicy": "Orphan"},
                "data": [{"secretKey": "password", "remoteRef": {"key": "db/password"}}],
            },
        }
        findings = self.m.check_external_secret(spec)
        self.assertTrue(any("Orphan" in f["issue"] for f in findings))

    def test_deletion_policy_flagged(self):
        """deletionPolicy Retain is flagged (warning)."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "ExternalSecret",
            "spec": {
                "refreshInterval": "1h",
                "secretStoreRef": {"name": "vault", "kind": "SecretStore"},
                "target": {"name": "my-secret", "deletionPolicy": "Retain"},
                "data": [{"secretKey": "password", "remoteRef": {"key": "db/password"}}],
            },
        }
        findings = self.m.check_external_secret(spec)
        self.assertTrue(any("Retain" in f["issue"] for f in findings))

    # --- data vs dataFrom checks ---
    def test_no_data_flagged(self):
        """Missing data or dataFrom is flagged."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "ExternalSecret",
            "spec": {
                "refreshInterval": "1h",
                "secretStoreRef": {"name": "vault", "kind": "SecretStore"},
                "target": {"name": "my-secret"},
            },
        }
        findings = self.m.check_external_secret(spec)
        self.assertTrue(any("data" in f["issue"].lower() for f in findings))

    def test_dataFrom_accepted(self):
        """dataFrom is accepted."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "ExternalSecret",
            "spec": {
                "refreshInterval": "1h",
                "secretStoreRef": {"name": "vault", "kind": "SecretStore"},
                "target": {"name": "my-secret"},
                "dataFrom": [{"extract": {"key": "db/all"}}],
            },
        }
        findings = self.m.check_external_secret(spec)
        self.assertFalse(any("data" in f["issue"].lower() and "missing" in f["issue"].lower() for f in findings))

    # --- parse_duration ---
    def test_parse_duration_hours(self):
        """Parse hours."""
        result = self.m.parse_duration_seconds("2h")
        self.assertEqual(result, 7200)

    def test_parse_duration_minutes(self):
        """Parse minutes."""
        result = self.m.parse_duration_seconds("30m")
        self.assertEqual(result, 1800)

    def test_parse_duration_seconds(self):
        """Parse seconds."""
        result = self.m.parse_duration_seconds("300s")
        self.assertEqual(result, 300)

    def test_parse_duration_combined(self):
        """Parse combined."""
        result = self.m.parse_duration_seconds("1h30m")
        self.assertEqual(result, 5400)

    def test_parse_duration_invalid(self):
        """Invalid returns None."""
        result = self.m.parse_duration_seconds("invalid")
        self.assertIsNone(result)

    # --- YAML parsing ---
    def test_check_yaml_file(self):
        """Check YAML file."""
        findings = self.m.check_yaml_file(
            Path(__file__).parent / "fixtures" / "broken-es.yaml"
        )
        self.assertGreater(len(findings), 0)

    def test_check_yaml_file_good(self):
        """Good YAML has no errors."""
        findings = self.m.check_yaml_file(
            Path(__file__).parent / "fixtures" / "good-es.yaml"
        )
        errors = [f for f in findings if f["severity"] == "error"]
        self.assertEqual(len(errors), 0)


class TestEsoCheckSecretStore(unittest.TestCase):
    """Test SecretStore checks."""

    @classmethod
    def setUpClass(cls):
        import eso_check

        cls.m = eso_check

    def test_secret_store_no_provider_flagged(self):
        """Missing provider is flagged."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "SecretStore",
            "metadata": {"name": "vault"},
            "spec": {"controller": "default"},  # No provider
        }
        findings = self.m.check_secret_store(spec)
        self.assertTrue(any("provider" in f["issue"].lower() for f in findings))

    def test_secret_store_vault_provider_accepted(self):
        """Vault provider is accepted."""
        spec = {
            "apiVersion": "external-secrets.io/v1beta1",
            "kind": "SecretStore",
            "metadata": {"name": "vault"},
            "spec": {
                "provider": {
                    "vault": {
                        "server": "https://vault.example.com",
                        "auth": {"kubernetes": {"role": "app"}},
                    }
                }
            },
        }
        findings = self.m.check_secret_store(spec)
        self.assertFalse(any("provider" in f["issue"].lower() and "missing" in f["issue"].lower() for f in findings))


if __name__ == "__main__":
    unittest.main()
