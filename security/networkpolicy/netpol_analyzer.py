#!/usr/bin/env python3
"""
NetworkPolicy Analyzer

Analyzes Kubernetes NetworkPolicies for:
- Default deny detection (ingress/egress)
- DNS egress rule presence
- Pod isolation status
- Common misconfigurations

Sources (snippets, not opened):
- NetworkPolicies are whitelist-based once applied
- Default deny blocks all traffic until explicitly allowed
- Forgetting DNS egress is a common mistake

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    yaml = None


def labels_match(selector: dict[str, Any], labels: dict[str, str]) -> bool:
    """Check if selector matches labels."""
    match_labels = selector.get("matchLabels", {})
    if not match_labels:
        return True
    for key, value in match_labels.items():
        if labels.get(key) != value:
            return False
    return True


def policy_selects_pod(policy: dict[str, Any], pod: dict[str, Any]) -> bool:
    """Check if a NetworkPolicy selects a pod."""
    policy_ns = policy.get("metadata", {}).get("namespace", "default")
    pod_ns = pod.get("metadata", {}).get("namespace", "default")

    if policy_ns != pod_ns:
        return False

    pod_selector = policy.get("spec", {}).get("podSelector", {})
    pod_labels = pod.get("metadata", {}).get("labels", {})

    return labels_match(pod_selector, pod_labels)


def is_ingress_policy(policy: dict[str, Any]) -> bool:
    """Check if policy applies to ingress."""
    spec = policy.get("spec", {})
    policy_types = spec.get("policyTypes", [])

    if "Ingress" in policy_types:
        return True
    if not policy_types and "ingress" in spec:
        return True
    return False


def is_egress_policy(policy: dict[str, Any]) -> bool:
    """Check if policy applies to egress."""
    spec = policy.get("spec", {})
    policy_types = spec.get("policyTypes", [])

    if "Egress" in policy_types:
        return True
    return False


def is_default_deny_ingress(policy: dict[str, Any]) -> bool:
    """Check if policy is a default deny for ingress."""
    spec = policy.get("spec", {})

    # Must select all pods (empty podSelector)
    pod_selector = spec.get("podSelector", {})
    if pod_selector.get("matchLabels"):
        return False

    # Must be ingress policy
    if not is_ingress_policy(policy):
        return False

    # Must have no ingress rules (or empty ingress list)
    ingress = spec.get("ingress")
    if ingress and len(ingress) > 0:
        return False

    return True


def is_default_deny_egress(policy: dict[str, Any]) -> bool:
    """Check if policy is a default deny for egress."""
    spec = policy.get("spec", {})

    # Must select all pods (empty podSelector)
    pod_selector = spec.get("podSelector", {})
    if pod_selector.get("matchLabels"):
        return False

    # Must be egress policy
    if not is_egress_policy(policy):
        return False

    # Must have no egress rules (or empty egress list)
    egress = spec.get("egress")
    if egress and len(egress) > 0:
        return False

    return True


def allows_dns_egress(policy: dict[str, Any]) -> bool:
    """Check if policy allows DNS egress to kube-system."""
    spec = policy.get("spec", {})
    egress = spec.get("egress", [])

    for rule in egress:
        ports = rule.get("ports", [])
        to = rule.get("to", [])

        # Check if port 53 UDP is allowed
        dns_port = False
        for port in ports:
            if port.get("port") == 53:
                if port.get("protocol", "TCP") in ["UDP", "TCP"]:
                    dns_port = True
                    break

        if not dns_port:
            continue

        # Check if destination includes kube-system
        for dest in to:
            ns_selector = dest.get("namespaceSelector", {})
            # Allow all namespaces (empty selector)
            if ns_selector == {}:
                return True
            # Specific kube-system selector
            match_labels = ns_selector.get("matchLabels", {})
            if match_labels.get("kubernetes.io/metadata.name") == "kube-system":
                return True

    return False


def namespace_selector_matches(selector: dict[str, Any], namespace: dict[str, Any]) -> bool:
    """Check if namespace selector matches a namespace."""
    if not selector:
        return True  # Empty selector matches all

    match_labels = selector.get("matchLabels", {})
    ns_labels = namespace.get("metadata", {}).get("labels", {})

    return labels_match({"matchLabels": match_labels}, ns_labels)


def port_matches(port: int, protocol: str, rule_ports: list[dict[str, Any]]) -> bool:
    """Check if a port matches any rule port."""
    if not rule_ports:
        return True  # No ports means all ports

    for rp in rule_ports:
        rp_protocol = rp.get("protocol", "TCP")
        if rp_protocol != protocol:
            continue

        rp_port = rp.get("port")
        end_port = rp.get("endPort")

        if end_port:
            if rp_port <= port <= end_port:
                return True
        elif rp_port == port:
            return True

    return False


def analyze_pod_isolation(pod: dict[str, Any], policies: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze a pod's isolation status."""
    result = {
        "pod_name": pod.get("metadata", {}).get("name", "unknown"),
        "namespace": pod.get("metadata", {}).get("namespace", "default"),
        "ingress_isolated": False,
        "egress_isolated": False,
        "selecting_policies": [],
    }

    for policy in policies:
        if policy_selects_pod(policy, pod):
            policy_name = policy.get("metadata", {}).get("name", "unknown")
            result["selecting_policies"].append(policy_name)

            if is_ingress_policy(policy):
                result["ingress_isolated"] = True
            if is_egress_policy(policy):
                result["egress_isolated"] = True

    return result


def check_policy_issues(policy: dict[str, Any]) -> list[dict[str, Any]]:
    """Check a NetworkPolicy for common issues."""
    issues = []
    metadata = policy.get("metadata", {})
    name = metadata.get("name", "unknown")
    namespace = metadata.get("namespace", "default")
    spec = policy.get("spec", {})

    # Check for egress policy without DNS
    if is_egress_policy(policy):
        egress = spec.get("egress", [])
        if egress and not allows_dns_egress(policy):
            issues.append({
                "namespace": namespace,
                "policy": name,
                "issue": "Egress policy without DNS allow rule",
                "severity": "warning",
                "recommendation": "Add rule allowing UDP/53 to kube-system for DNS resolution",
            })

    # Check for overly permissive rules
    ingress = spec.get("ingress", [])
    for i, rule in enumerate(ingress):
        if not rule.get("from") and not rule.get("ports"):
            issues.append({
                "namespace": namespace,
                "policy": name,
                "issue": f"Ingress rule {i} allows all traffic (no from or ports)",
                "severity": "info",
                "recommendation": "Consider narrowing the rule with from selectors or ports",
            })

    egress = spec.get("egress", [])
    for i, rule in enumerate(egress):
        if not rule.get("to") and not rule.get("ports"):
            issues.append({
                "namespace": namespace,
                "policy": name,
                "issue": f"Egress rule {i} allows all traffic (no to or ports)",
                "severity": "info",
                "recommendation": "Consider narrowing the rule with to selectors or ports",
            })

    return issues


def analyze_policies(policies: list[dict[str, Any]]) -> dict[str, Any]:
    """Analyze a set of NetworkPolicies."""
    namespaces = {}

    for policy in policies:
        ns = policy.get("metadata", {}).get("namespace", "default")
        if ns not in namespaces:
            namespaces[ns] = {
                "policies": [],
                "default_deny_ingress": False,
                "default_deny_egress": False,
            }

        namespaces[ns]["policies"].append(policy.get("metadata", {}).get("name"))

        if is_default_deny_ingress(policy):
            namespaces[ns]["default_deny_ingress"] = True
        if is_default_deny_egress(policy):
            namespaces[ns]["default_deny_egress"] = True

    all_issues = []
    for policy in policies:
        all_issues.extend(check_policy_issues(policy))

    return {
        "total": len(policies),
        "namespaces": namespaces,
        "default_deny": {
            "ingress": sum(1 for ns in namespaces.values() if ns["default_deny_ingress"]),
            "egress": sum(1 for ns in namespaces.values() if ns["default_deny_egress"]),
        },
        "issues": all_issues,
    }


def main():
    """Run NetworkPolicy analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Analyze NetworkPolicies")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("files", nargs="*", help="YAML files to analyze")
    args = parser.parse_args()

    policies = []

    for f in args.files:
        path = Path(f)
        if path.exists():
            content = path.read_text()
            if yaml:
                for doc in yaml.safe_load_all(content):
                    if doc and doc.get("kind") == "NetworkPolicy":
                        policies.append(doc)

    if not policies:
        print("No NetworkPolicies found")
        sys.exit(0)

    summary = analyze_policies(policies)

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Total policies: {summary['total']}")
        print(f"Namespaces with default deny ingress: {summary['default_deny']['ingress']}")
        print(f"Namespaces with default deny egress: {summary['default_deny']['egress']}")
        print()

        for ns, info in summary["namespaces"].items():
            print(f"Namespace: {ns}")
            print(f"  Policies: {', '.join(info['policies'])}")
            print(f"  Default deny ingress: {info['default_deny_ingress']}")
            print(f"  Default deny egress: {info['default_deny_egress']}")
            print()

        if summary["issues"]:
            print("Issues:")
            for issue in summary["issues"]:
                print(f"  [{issue['severity'].upper()}] {issue['namespace']}/{issue['policy']}")
                print(f"    {issue['issue']}")
                print(f"    -> {issue['recommendation']}")
                print()

    sys.exit(1 if any(i["severity"] == "error" for i in summary["issues"]) else 0)


if __name__ == "__main__":
    main()
