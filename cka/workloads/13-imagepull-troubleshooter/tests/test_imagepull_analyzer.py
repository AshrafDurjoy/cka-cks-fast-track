#!/usr/bin/env python3
"""Unit tests for ImagePull troubleshooter."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
import imagepull_analyzer as m


class TestImageParsing(unittest.TestCase):
    """Test image name parsing."""

    def test_parse_full_image(self):
        """Parse full image with registry."""
        result = m.parse_image("docker.io/library/nginx:1.25")
        self.assertEqual(result["registry"], "docker.io")
        self.assertEqual(result["repository"], "library/nginx")
        self.assertEqual(result["tag"], "1.25")

    def test_parse_short_image(self):
        """Parse short image name."""
        result = m.parse_image("nginx")
        self.assertEqual(result["registry"], "docker.io")
        self.assertEqual(result["repository"], "library/nginx")
        self.assertEqual(result["tag"], "latest")

    def test_parse_private_registry(self):
        """Parse private registry image."""
        result = m.parse_image("gcr.io/my-project/app:v1")
        self.assertEqual(result["registry"], "gcr.io")
        self.assertEqual(result["repository"], "my-project/app")
        self.assertEqual(result["tag"], "v1")

    def test_parse_digest(self):
        """Parse image with digest."""
        result = m.parse_image("nginx@sha256:abc123")
        self.assertEqual(result["digest"], "sha256:abc123")


class TestPodStatus(unittest.TestCase):
    """Test pod status analysis."""

    def test_detect_imagepullbackoff(self):
        """Detect ImagePullBackOff."""
        pod = {
            "status": {
                "containerStatuses": [{
                    "name": "app",
                    "state": {"waiting": {"reason": "ImagePullBackOff"}}
                }]
            }
        }
        status = m.get_container_status(pod, "app")
        self.assertEqual(status["reason"], "ImagePullBackOff")

    def test_detect_errimagepull(self):
        """Detect ErrImagePull."""
        pod = {
            "status": {
                "containerStatuses": [{
                    "name": "app",
                    "state": {"waiting": {"reason": "ErrImagePull", "message": "pull failed"}}
                }]
            }
        }
        status = m.get_container_status(pod, "app")
        self.assertEqual(status["reason"], "ErrImagePull")


class TestDiagnosis(unittest.TestCase):
    """Test diagnosis logic."""

    def test_diagnose_wrong_tag(self):
        """Diagnose wrong image tag."""
        image = "nginx:nonexistent-tag"
        message = "manifest for nginx:nonexistent-tag not found"
        diag = m.diagnose_pull_error(image, message)
        self.assertEqual(diag["issue"], "tag_not_found")

    def test_diagnose_auth_required(self):
        """Diagnose auth required."""
        image = "gcr.io/private/app:v1"
        message = "unauthorized: authentication required"
        diag = m.diagnose_pull_error(image, message)
        self.assertEqual(diag["issue"], "auth_required")

    def test_diagnose_rate_limit(self):
        """Diagnose Docker Hub rate limit."""
        image = "myapp:latest"
        message = "toomanyrequests: You have reached your pull rate limit"
        diag = m.diagnose_pull_error(image, message)
        self.assertEqual(diag["issue"], "rate_limited")

    def test_diagnose_not_found(self):
        """Diagnose image not found."""
        image = "nosuchimage:latest"
        message = "pull access denied for nosuchimage, repository does not exist"
        diag = m.diagnose_pull_error(image, message)
        self.assertEqual(diag["issue"], "not_found")


class TestRecommendations(unittest.TestCase):
    """Test recommendations."""

    def test_tag_not_found_rec(self):
        """Recommendations for wrong tag."""
        diag = {"issue": "tag_not_found", "image": "nginx:wrong"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("tag" in r.lower() for r in recs))

    def test_auth_required_rec(self):
        """Recommendations for auth required."""
        diag = {"issue": "auth_required", "image": "gcr.io/private/app:v1"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("secret" in r.lower() or "imagepullsecret" in r.lower() for r in recs))

    def test_rate_limit_rec(self):
        """Recommendations for rate limit."""
        diag = {"issue": "rate_limited"}
        recs = m.get_recommendations(diag)
        self.assertTrue(any("rate" in r.lower() or "authenticate" in r.lower() for r in recs))


class TestSecretCheck(unittest.TestCase):
    """Test imagePullSecrets check."""

    def test_has_pull_secret(self):
        """Pod has imagePullSecrets."""
        pod = {"spec": {"imagePullSecrets": [{"name": "regcred"}]}}
        self.assertTrue(m.has_pull_secrets(pod))

    def test_no_pull_secret(self):
        """Pod has no imagePullSecrets."""
        pod = {"spec": {}}
        self.assertFalse(m.has_pull_secrets(pod))


if __name__ == "__main__":
    unittest.main()
