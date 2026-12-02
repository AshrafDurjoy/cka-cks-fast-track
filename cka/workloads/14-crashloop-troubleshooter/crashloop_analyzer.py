#!/usr/bin/env python3
"""
CrashLoopBackOff Troubleshooter

Diagnoses container crash issues:
- OOMKilled (exit code 137)
- Application errors (exit code 1)
- Segmentation faults (exit code 139)
- Configuration issues
- Liveness probe failures

Sources (snippets, not opened):
- CrashLoopBackOff is a symptom, not a cause
- Exit code 137 = 128 + 9 (SIGKILL) = OOMKilled
- Exit code 143 = 128 + 15 (SIGTERM) = graceful shutdown
- Exponential backoff: 10s, 20s, 40s... up to 5m

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


SIGNALS = {
    1: "SIGHUP",
    2: "SIGINT",
    6: "SIGABRT",
    9: "SIGKILL",
    11: "SIGSEGV",
    15: "SIGTERM",
}


def interpret_exit_code(code: int) -> dict[str, Any]:
    """Interpret container exit code."""
    if code == 0:
        return {"category": "success", "detail": "Container exited normally"}

    # Exit codes > 128 mean killed by signal
    if code > 128:
        signal_num = code - 128
        signal_name = SIGNALS.get(signal_num, f"signal {signal_num}")

        if signal_num == 9:
            return {
                "category": "oom_killed",
                "signal": f"SIGKILL ({signal_num})",
                "detail": "Container was killed (usually OOMKilled)",
            }
        elif signal_num == 15:
            return {
                "category": "terminated",
                "signal": f"SIGTERM ({signal_num})",
                "detail": "Container received termination signal",
            }
        elif signal_num == 11:
            return {
                "category": "crash",
                "signal": f"SIGSEGV ({signal_num})",
                "detail": "Segmentation fault (memory access violation)",
            }
        else:
            return {
                "category": "killed",
                "signal": f"{signal_name} ({signal_num})",
                "detail": f"Container killed by {signal_name}",
            }

    # Regular exit codes
    return {
        "category": "application_error",
        "detail": f"Application exited with code {code}",
    }


def get_container_status(pod: dict[str, Any], container_name: str) -> dict[str, Any]:
    """Get container status from pod."""
    statuses = pod.get("status", {}).get("containerStatuses", [])
    init_statuses = pod.get("status", {}).get("initContainerStatuses", [])

    for status in statuses + init_statuses:
        if status.get("name") == container_name:
            waiting = status.get("state", {}).get("waiting", {})
            last_terminated = status.get("lastState", {}).get("terminated", {})

            return {
                "reason": waiting.get("reason", ""),
                "message": waiting.get("message", ""),
                "restart_count": status.get("restartCount", 0),
                "last_exit_code": last_terminated.get("exitCode"),
                "termination_reason": last_terminated.get("reason", ""),
                "termination_message": last_terminated.get("message", ""),
            }

    return {}


def has_resource_limit(container: dict[str, Any], resource: str) -> bool:
    """Check if container has a resource limit."""
    limits = container.get("resources", {}).get("limits", {})
    return resource in limits


def diagnose_crashloop(status: dict[str, Any]) -> dict[str, Any]:
    """Diagnose CrashLoopBackOff from container status."""
    exit_code = status.get("last_exit_code")
    term_reason = status.get("termination_reason", "")

    # OOMKilled
    if term_reason == "OOMKilled" or exit_code == 137:
        return {
            "issue": "oom_killed",
            "detail": "Container exceeded memory limit",
            "exit_code": exit_code,
        }

    # Segfault
    if exit_code == 139:
        return {
            "issue": "crash",
            "detail": "Container crashed with segmentation fault",
            "exit_code": exit_code,
        }

    # Application error
    if exit_code and exit_code > 0 and exit_code < 128:
        return {
            "issue": "application_error",
            "detail": f"Application exited with error code {exit_code}",
            "exit_code": exit_code,
        }

    # Terminated by signal
    if exit_code and exit_code > 128:
        interp = interpret_exit_code(exit_code)
        return {
            "issue": interp["category"],
            "detail": interp["detail"],
            "exit_code": exit_code,
            "signal": interp.get("signal", ""),
        }

    return {
        "issue": "unknown",
        "detail": "Could not determine crash cause",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "oom_killed":
        recs.extend([
            "Container exceeded memory limit and was killed",
            "Fix 1: Increase memory limit in resources.limits.memory",
            "Fix 2: Reduce application memory usage",
            "Fix 3: Check for memory leaks in the application",
            "Debug: kubectl top pod <name> to see current usage",
        ])

    elif issue == "application_error":
        recs.extend([
            "Application exited with an error",
            "Check logs: kubectl logs <pod> [--previous]",
            "Common causes: missing config, bad env vars, failed dependency",
            "Check required ConfigMaps and Secrets exist",
            "Verify environment variables are set correctly",
        ])

    elif issue == "crash":
        recs.extend([
            "Container crashed (segmentation fault)",
            "This is usually a bug in the application code",
            "Check if running on correct architecture (amd64 vs arm64)",
            "Check for native library compatibility",
            "Debug with kubectl debug or ephemeral container",
        ])

    elif issue == "terminated":
        recs.extend([
            "Container received SIGTERM",
            "This may be from a liveness probe failure",
            "Check liveness probe configuration",
            "kubectl describe pod <name> | grep -A5 Liveness",
        ])

    else:
        recs.extend([
            "kubectl logs <pod> --previous  # See last run's logs",
            "kubectl describe pod <name>    # Check events",
            "kubectl get events -n <ns>     # Check namespace events",
        ])

    return recs


def analyze_crashloop(
    pod: dict[str, Any],
    container_name: str
) -> dict[str, Any]:
    """Full CrashLoopBackOff analysis."""
    status = get_container_status(pod, container_name)
    diagnosis = diagnose_crashloop(status)
    diagnosis["container"] = container_name
    diagnosis["restart_count"] = status.get("restart_count", 0)
    diagnosis["recommendations"] = get_recommendations(diagnosis)

    # Add exit code interpretation
    if status.get("last_exit_code") is not None:
        diagnosis["exit_code_interpretation"] = interpret_exit_code(status["last_exit_code"])

    return diagnosis


def main():
    """Run CrashLoopBackOff analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Troubleshoot CrashLoopBackOff")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--exit-code", type=int, help="Interpret exit code")
    args = parser.parse_args()

    if args.exit_code is not None:
        result = interpret_exit_code(args.exit_code)
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            print(f"Exit code: {args.exit_code}")
            print(f"Category: {result['category']}")
            print(f"Detail: {result['detail']}")
            if 'signal' in result:
                print(f"Signal: {result['signal']}")
        sys.exit(0)

    # Demo with sample data
    sample_status = {
        "last_exit_code": 137,
        "termination_reason": "OOMKilled",
        "restart_count": 5,
    }
    diagnosis = diagnose_crashloop(sample_status)
    diagnosis["recommendations"] = get_recommendations(diagnosis)
    diagnosis["exit_code_interpretation"] = interpret_exit_code(137)

    if args.json:
        print(json.dumps(diagnosis, indent=2))
    else:
        print(f"Issue: {diagnosis['issue']}")
        print(f"Detail: {diagnosis.get('detail', 'N/A')}")
        print(f"Exit Code: {diagnosis.get('exit_code', 'N/A')}")
        print("Recommendations:")
        for rec in diagnosis.get("recommendations", []):
            print(f"  - {rec}")

    sys.exit(0)


if __name__ == "__main__":
    main()
