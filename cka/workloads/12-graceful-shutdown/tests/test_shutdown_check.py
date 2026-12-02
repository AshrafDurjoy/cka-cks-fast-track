#!/usr/bin/env python3
"""Unit tests for graceful shutdown checker - written first (TDD)."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class TestShutdownCheck(unittest.TestCase):
    """Test shutdown_check.py checker."""

    @classmethod
    def setUpClass(cls):
        import shutdown_check

        cls.m = shutdown_check

    # --- preStop hook checks ---
    def test_no_prestop_flagged(self):
        """Missing preStop hook is flagged."""
        spec = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [{"name": "app", "image": "nginx"}],
                        "terminationGracePeriodSeconds": 30,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertTrue(any("preStop" in f["issue"] for f in findings))

    def test_prestop_present_no_flag(self):
        """preStop hook present is not flagged."""
        spec = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [
                            {
                                "name": "app",
                                "image": "nginx",
                                "lifecycle": {
                                    "preStop": {
                                        "exec": {"command": ["sh", "-c", "sleep 10"]}
                                    }
                                },
                            }
                        ],
                        "terminationGracePeriodSeconds": 30,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertFalse(any("preStop" in f["issue"] for f in findings))

    def test_prestop_short_sleep_flagged(self):
        """preStop sleep < 5s is flagged."""
        spec = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [
                            {
                                "name": "app",
                                "image": "nginx",
                                "lifecycle": {
                                    "preStop": {
                                        "exec": {"command": ["sleep", "2"]}
                                    }
                                },
                            }
                        ],
                        "terminationGracePeriodSeconds": 30,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertTrue(any("short" in f["issue"].lower() for f in findings))

    def test_prestop_good_sleep_no_flag(self):
        """preStop sleep 5-15s is not flagged for duration."""
        spec = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [
                            {
                                "name": "app",
                                "image": "nginx",
                                "lifecycle": {
                                    "preStop": {
                                        "exec": {"command": ["sh", "-c", "sleep 10"]}
                                    }
                                },
                            }
                        ],
                        "terminationGracePeriodSeconds": 30,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertFalse(any("short" in f["issue"].lower() for f in findings))

    # --- terminationGracePeriodSeconds checks ---
    def test_default_grace_period_flagged(self):
        """Missing or default (30s) grace period with long drain is flagged."""
        spec = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [
                            {
                                "name": "app",
                                "image": "nginx",
                                "lifecycle": {
                                    "preStop": {
                                        "exec": {"command": ["sh", "-c", "sleep 25"]}
                                    }
                                },
                            }
                        ],
                        # No terminationGracePeriodSeconds = 30s default
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertTrue(
            any("grace" in f["issue"].lower() for f in findings)
        )

    def test_sufficient_grace_period_no_flag(self):
        """Sufficient grace period is not flagged."""
        spec = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [
                            {
                                "name": "app",
                                "image": "nginx",
                                "lifecycle": {
                                    "preStop": {
                                        "exec": {"command": ["sh", "-c", "sleep 10"]}
                                    }
                                },
                            }
                        ],
                        "terminationGracePeriodSeconds": 60,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertFalse(
            any("insufficient" in f["issue"].lower() for f in findings)
        )

    # --- minReadySeconds checks ---
    def test_no_minready_flagged(self):
        """Missing minReadySeconds with preStop is flagged."""
        spec = {
            "spec": {
                "minReadySeconds": 0,
                "template": {
                    "spec": {
                        "containers": [
                            {
                                "name": "app",
                                "image": "nginx",
                                "lifecycle": {
                                    "preStop": {
                                        "exec": {"command": ["sh", "-c", "sleep 10"]}
                                    }
                                },
                            }
                        ],
                        "terminationGracePeriodSeconds": 30,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertTrue(any("minReadySeconds" in f["issue"] for f in findings))

    def test_minready_present_no_flag(self):
        """minReadySeconds > 0 is not flagged."""
        spec = {
            "spec": {
                "minReadySeconds": 5,
                "template": {
                    "spec": {
                        "containers": [
                            {
                                "name": "app",
                                "image": "nginx",
                                "lifecycle": {
                                    "preStop": {
                                        "exec": {"command": ["sh", "-c", "sleep 10"]}
                                    }
                                },
                            }
                        ],
                        "terminationGracePeriodSeconds": 30,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertFalse(any("minReadySeconds" in f["issue"] for f in findings))

    # --- readinessProbe checks ---
    def test_no_readiness_probe_flagged(self):
        """Missing readinessProbe is flagged."""
        spec = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [{"name": "app", "image": "nginx"}],
                        "terminationGracePeriodSeconds": 30,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertTrue(any("readinessProbe" in f["issue"] for f in findings))

    def test_readiness_probe_present_no_flag(self):
        """readinessProbe present is not flagged for absence."""
        spec = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [
                            {
                                "name": "app",
                                "image": "nginx",
                                "readinessProbe": {
                                    "httpGet": {"path": "/health", "port": 8080}
                                },
                            }
                        ],
                        "terminationGracePeriodSeconds": 30,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertFalse(
            any(
                "readinessProbe" in f["issue"] and "missing" in f["issue"].lower()
                for f in findings
            )
        )

    # --- multi-container checks ---
    def test_multiple_containers_all_checked(self):
        """All containers are checked."""
        spec = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [
                            {"name": "app", "image": "nginx"},
                            {"name": "sidecar", "image": "envoy"},
                        ],
                        "terminationGracePeriodSeconds": 30,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        # Both containers should be flagged for missing preStop
        prestop_findings = [f for f in findings if "preStop" in f["issue"]]
        self.assertEqual(len(prestop_findings), 2)

    # --- parse_sleep_duration ---
    def test_parse_sleep_simple(self):
        """Parse simple sleep command."""
        cmd = ["sleep", "10"]
        result = self.m.parse_sleep_duration(cmd)
        self.assertEqual(result, 10)

    def test_parse_sleep_sh_c(self):
        """Parse sh -c sleep command."""
        cmd = ["sh", "-c", "sleep 15"]
        result = self.m.parse_sleep_duration(cmd)
        self.assertEqual(result, 15)

    def test_parse_sleep_with_semicolon(self):
        """Parse sleep with other commands."""
        cmd = ["sh", "-c", "sleep 5; echo done"]
        result = self.m.parse_sleep_duration(cmd)
        self.assertEqual(result, 5)

    def test_parse_sleep_no_sleep(self):
        """Return 0 if no sleep found."""
        cmd = ["nginx", "-g", "daemon off;"]
        result = self.m.parse_sleep_duration(cmd)
        self.assertEqual(result, 0)

    # --- YAML parsing ---
    def test_check_yaml_file(self):
        """Check YAML file."""
        findings = self.m.check_yaml_file(
            Path(__file__).parent / "fixtures" / "broken-deployment.yaml"
        )
        self.assertGreater(len(findings), 0)

    def test_check_yaml_file_good(self):
        """Good YAML has fewer findings."""
        findings = self.m.check_yaml_file(
            Path(__file__).parent / "fixtures" / "good-deployment.yaml"
        )
        # Good deployment may still have warnings
        errors = [f for f in findings if f["severity"] == "error"]
        self.assertEqual(len(errors), 0)


class TestShutdownCheckEdgeCases(unittest.TestCase):
    """Edge case tests."""

    @classmethod
    def setUpClass(cls):
        import shutdown_check

        cls.m = shutdown_check

    def test_empty_spec(self):
        """Empty spec does not crash."""
        findings = self.m.check_graceful_shutdown({})
        self.assertIsInstance(findings, list)

    def test_statefulset(self):
        """StatefulSet is also checked."""
        spec = {
            "kind": "StatefulSet",
            "spec": {
                "template": {
                    "spec": {
                        "containers": [{"name": "db", "image": "postgres"}],
                        "terminationGracePeriodSeconds": 60,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertTrue(any("preStop" in f["issue"] for f in findings))

    def test_http_prestop(self):
        """HTTP preStop is recognized."""
        spec = {
            "spec": {
                "template": {
                    "spec": {
                        "containers": [
                            {
                                "name": "app",
                                "image": "nginx",
                                "lifecycle": {
                                    "preStop": {
                                        "httpGet": {"path": "/shutdown", "port": 8080}
                                    }
                                },
                            }
                        ],
                        "terminationGracePeriodSeconds": 30,
                    }
                }
            }
        }
        findings = self.m.check_graceful_shutdown(spec)
        self.assertFalse(any("preStop" in f["issue"] and "missing" in f["issue"].lower() for f in findings))


if __name__ == "__main__":
    unittest.main()
