#!/usr/bin/env python3
"""Unit tests for Container Runtime troubleshooter."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import runtime_troubleshooter as m


class TestRuntimeDetection(unittest.TestCase):
    """Test container runtime detection."""

    def test_detect_containerd(self):
        """Detect containerd from socket."""
        socket = "/run/containerd/containerd.sock"
        result = m.detect_runtime(socket)
        self.assertEqual(result["runtime"], "containerd")

    def test_detect_crio(self):
        """Detect CRI-O from socket."""
        socket = "/var/run/crio/crio.sock"
        result = m.detect_runtime(socket)
        self.assertEqual(result["runtime"], "cri-o")

    def test_detect_docker(self):
        """Detect Docker from socket."""
        socket = "/var/run/docker.sock"
        result = m.detect_runtime(socket)
        self.assertEqual(result["runtime"], "docker")


class TestErrorDiagnosis(unittest.TestCase):
    """Test error diagnosis."""

    def test_cri_v1_not_implemented(self):
        """Diagnose CRI v1 not implemented."""
        error = "CRI v1 runtime API is not implemented"
        diag = m.diagnose_runtime_error(error)
        self.assertEqual(diag["issue"], "cri_version")

    def test_socket_not_found(self):
        """Diagnose socket not found."""
        error = "cannot connect to the container runtime"
        diag = m.diagnose_runtime_error(error)
        self.assertEqual(diag["issue"], "socket_unavailable")

    def test_sandbox_creation_failed(self):
        """Diagnose sandbox creation failure."""
        error = "failed to create sandbox"
        diag = m.diagnose_runtime_error(error)
        self.assertEqual(diag["issue"], "sandbox_failure")

    def test_cni_error(self):
        """Diagnose CNI error."""
        error = "cni plugin not initialized"
        diag = m.diagnose_runtime_error(error)
        self.assertEqual(diag["issue"], "cni_error")


class TestCrictlCommands(unittest.TestCase):
    """Test crictl command generation."""

    def test_list_containers(self):
        """Generate list containers command."""
        cmd = m.get_crictl_command("ps")
        self.assertEqual(cmd, "crictl ps")

    def test_list_pods(self):
        """Generate list pods command."""
        cmd = m.get_crictl_command("pods")
        self.assertEqual(cmd, "crictl pods")

    def test_inspect_container(self):
        """Generate inspect command."""
        cmd = m.get_crictl_command("inspect", "abc123")
        self.assertEqual(cmd, "crictl inspect abc123")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_cri_version_recommendations(self):
        """Recommendations for CRI version error."""
        diag = {"issue": "cri_version"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("containerd" in r.lower() for r in recs))

    def test_socket_recommendations(self):
        """Recommendations for socket error."""
        diag = {"issue": "socket_unavailable"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("systemctl" in r.lower() or "socket" in r.lower() for r in recs))


class TestSocketPaths(unittest.TestCase):
    """Test socket path resolution."""

    def test_containerd_socket(self):
        """Containerd socket path."""
        path = m.get_socket_path("containerd")
        self.assertIn("containerd", path)

    def test_crio_socket(self):
        """CRI-O socket path."""
        path = m.get_socket_path("cri-o")
        self.assertIn("crio", path)


if __name__ == "__main__":
    unittest.main()
