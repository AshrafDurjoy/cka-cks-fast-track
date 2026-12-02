#!/usr/bin/env python3
"""
Job/CronJob Troubleshooter for Kubernetes

Diagnoses Job and CronJob issues:
- BackoffLimitExceeded
- DeadlineExceeded
- CronJob not scheduling
- Suspended jobs

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import sys
from typing import Any


def analyze_job_status(status: dict[str, Any]) -> dict[str, Any]:
    """Analyze job status."""
    if status.get("succeeded", 0) > 0:
        return {"status": "succeeded"}
    if status.get("failed", 0) > 0:
        return {"status": "failed", "failures": status["failed"]}
    if status.get("active", 0) > 0:
        return {"status": "running", "active": status["active"]}
    return {"status": "pending"}


def describe_cron(expression: str) -> str:
    """Describe cron expression in human terms."""
    parts = expression.split()
    if len(parts) != 5:
        return "Invalid cron expression"

    minute, hour, dom, month, dow = parts

    if expression == "* * * * *":
        return "Every minute"
    if minute == "0" and hour == "0" and dom == "*" and month == "*" and dow == "*":
        return "Daily at midnight"
    if minute == "0" and hour == "*":
        return "Every hour"

    return f"Cron: {expression}"


def diagnose_job_issue(error_message: str) -> dict[str, Any]:
    """Diagnose job issue from error."""
    error_lower = error_message.lower()

    if "backoff" in error_lower:
        return {
            "issue": "backoff_limit",
            "detail": "Job exceeded backoffLimit retries",
        }

    if "deadline" in error_lower:
        return {
            "issue": "deadline_exceeded",
            "detail": "Job exceeded activeDeadlineSeconds",
        }

    if "suspend" in error_lower:
        return {
            "issue": "suspended",
            "detail": "Job or CronJob is suspended",
        }

    return {
        "issue": "unknown",
        "detail": "Unknown job error",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "backoff_limit":
        recs.extend([
            "Job exceeded retry limit (backoffLimit)",
            "Check pod logs: kubectl logs job/<name>",
            "Increase backoffLimit or fix the error",
        ])

    elif issue == "deadline_exceeded":
        recs.extend([
            "Job ran too long (activeDeadlineSeconds)",
            "Increase deadline or optimize job",
        ])

    elif issue == "suspended":
        recs.extend([
            "Job/CronJob is suspended",
            "Resume: kubectl patch job <name> -p '{\"spec\":{\"suspend\":false}}'",
        ])

    return recs


def main():
    """Run Job/CronJob troubleshooter from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Job/CronJob troubleshooter")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    result = {
        "job_states": ["succeeded", "failed", "running", "pending"],
        "debug_commands": [
            "kubectl get jobs",
            "kubectl describe job <name>",
            "kubectl logs job/<name>",
            "kubectl get cronjobs",
        ],
    }

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Job/CronJob Troubleshooter")
        print("\nDebug commands:")
        for cmd in result["debug_commands"]:
            print(f"  $ {cmd}")

    sys.exit(0)


if __name__ == "__main__":
    main()
