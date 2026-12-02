#!/usr/bin/env python3
"""
ImagePull Troubleshooter

Diagnoses container image pull issues:
- Wrong image tag
- Private registry auth
- Docker Hub rate limits
- Image not found
- Network issues

Sources (snippets, not opened):
- ImagePullBackOff: failed pull, backing off with exponential delay
- ErrImagePull: immediate pull failure
- imagePullSecrets for private registries
- Docker Hub: 100 pulls/6h anonymous, 200 authenticated

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


def parse_image(image: str) -> dict[str, Any]:
    """Parse container image reference."""
    result = {
        "registry": "docker.io",
        "repository": "",
        "tag": "latest",
        "digest": None,
    }

    # Check for digest
    if "@" in image:
        parts = image.split("@")
        image = parts[0]
        result["digest"] = parts[1]

    # Check for tag
    if ":" in image:
        parts = image.rsplit(":", 1)
        image = parts[0]
        result["tag"] = parts[1]

    # Check for registry
    if "/" in image:
        parts = image.split("/", 1)
        # If first part has . or : it's a registry
        if "." in parts[0] or ":" in parts[0]:
            result["registry"] = parts[0]
            result["repository"] = parts[1]
        else:
            # Docker Hub with username
            result["repository"] = image
    else:
        # Official Docker Hub image
        result["repository"] = f"library/{image}"

    return result


def get_container_status(pod: dict[str, Any], container_name: str) -> dict[str, Any]:
    """Get container status from pod."""
    statuses = pod.get("status", {}).get("containerStatuses", [])
    init_statuses = pod.get("status", {}).get("initContainerStatuses", [])

    for status in statuses + init_statuses:
        if status.get("name") == container_name:
            waiting = status.get("state", {}).get("waiting", {})
            return {
                "reason": waiting.get("reason", ""),
                "message": waiting.get("message", ""),
            }

    return {"reason": "", "message": ""}


def has_pull_secrets(pod: dict[str, Any]) -> bool:
    """Check if pod has imagePullSecrets."""
    secrets = pod.get("spec", {}).get("imagePullSecrets", [])
    return len(secrets) > 0


def diagnose_pull_error(image: str, message: str) -> dict[str, Any]:
    """Diagnose image pull error from message."""
    message_lower = message.lower()

    # Tag not found
    if "not found" in message_lower and "manifest" in message_lower:
        return {
            "issue": "tag_not_found",
            "detail": "Image tag does not exist",
            "image": image,
        }

    # Auth required
    if "unauthorized" in message_lower or "authentication required" in message_lower:
        return {
            "issue": "auth_required",
            "detail": "Private registry requires authentication",
            "image": image,
        }

    # Rate limited
    if "toomanyrequests" in message_lower or "rate limit" in message_lower:
        return {
            "issue": "rate_limited",
            "detail": "Docker Hub rate limit exceeded",
            "image": image,
        }

    # Not found / access denied
    if "does not exist" in message_lower or "access denied" in message_lower:
        return {
            "issue": "not_found",
            "detail": "Image repository not found or access denied",
            "image": image,
        }

    # Network error
    if "timeout" in message_lower or "connection" in message_lower:
        return {
            "issue": "network_error",
            "detail": "Network error pulling image",
            "image": image,
        }

    return {
        "issue": "unknown",
        "detail": message,
        "image": image,
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")
    image = diagnosis.get("image", "")

    if issue == "tag_not_found":
        parsed = parse_image(image)
        recs.extend([
            f"Image tag '{parsed['tag']}' does not exist",
            "Verify the tag exists: docker pull <image> or check registry",
            "Common fix: use a valid tag like :latest or :stable",
            f"Check tags: https://hub.docker.com/r/{parsed['repository']}/tags (if Docker Hub)",
        ])

    elif issue == "auth_required":
        recs.extend([
            "Private registry requires authentication",
            "Create imagePullSecret: kubectl create secret docker-registry regcred --docker-server=<registry> --docker-username=<user> --docker-password=<pass>",
            "Add to pod: spec.imagePullSecrets: [{name: regcred}]",
            "Or add to ServiceAccount default pull secrets",
        ])

    elif issue == "rate_limited":
        recs.extend([
            "Docker Hub rate limit exceeded (100 pulls/6h anonymous)",
            "Fix 1: Authenticate to Docker Hub (200 pulls/6h)",
            "Fix 2: Use a registry mirror/proxy",
            "Fix 3: Use a different registry (gcr.io, quay.io)",
            "kubectl create secret docker-registry dockerhub --docker-server=docker.io --docker-username=<user> --docker-password=<token>",
        ])

    elif issue == "not_found":
        recs.extend([
            "Image repository not found",
            "Check image name spelling",
            "Verify repository exists in registry",
            "For private repos, ensure imagePullSecrets is set",
        ])

    elif issue == "network_error":
        recs.extend([
            "Network error reaching registry",
            "Check node can reach the registry",
            "Check cluster DNS resolves registry hostname",
            "Check firewall/proxy rules",
        ])

    else:
        recs.extend([
            "kubectl describe pod <name>  # Check events",
            "kubectl get events -n <ns>   # Check pull events",
            "Verify image: docker pull <image>",
        ])

    return recs


def analyze_image_pull(
    image: str,
    error_message: str,
    pod: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Full image pull analysis."""
    parsed = parse_image(image)
    diagnosis = diagnose_pull_error(image, error_message)
    diagnosis["parsed_image"] = parsed
    diagnosis["has_pull_secrets"] = has_pull_secrets(pod) if pod else False
    diagnosis["recommendations"] = get_recommendations(diagnosis)
    return diagnosis


def main():
    """Run image pull analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Troubleshoot image pull")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--image", default="nginx:latest", help="Image to analyze")
    parser.add_argument("--error", default="", help="Error message")
    parser.add_argument("--parse", metavar="IMAGE", help="Parse image reference")
    args = parser.parse_args()

    if args.parse:
        result = parse_image(args.parse)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"Registry: {result['registry']}")
            print(f"Repository: {result['repository']}")
            print(f"Tag: {result['tag']}")
            if result['digest']:
                print(f"Digest: {result['digest']}")
        sys.exit(0)

    # Demo with sample error
    error = args.error or "unauthorized: authentication required"
    result = analyze_image_pull(args.image, error)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Image: {args.image}")
        print(f"Issue: {result['issue']}")
        print(f"Detail: {result.get('detail', 'N/A')}")
        print("Recommendations:")
        for rec in result.get("recommendations", []):
            print(f"  - {rec}")

    sys.exit(0)


if __name__ == "__main__":
    main()
