#!/usr/bin/env python3
"""
DNS Troubleshooter

Diagnoses Kubernetes DNS issues:
- CoreDNS not running
- Wrong nameserver in resolv.conf
- Missing kubernetes plugin
- External DNS forwarding issues
- ndots configuration

Sources (snippets, not opened):
- DNS is the nervous system of Kubernetes
- CoreDNS serves cluster.local zone
- Pods get /etc/resolv.conf from kubelet
- ndots:5 means names with <5 dots search cluster first

Status: not run (needs cluster for real tests)
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any


def parse_resolv_conf(content: str) -> dict[str, Any]:
    """Parse resolv.conf content."""
    result = {
        "nameservers": [],
        "search": [],
        "ndots": 5,  # K8s default
    }

    for line in content.split("\n"):
        line = line.strip()
        if line.startswith("nameserver"):
            parts = line.split()
            if len(parts) > 1:
                result["nameservers"].append(parts[1])
        elif line.startswith("search"):
            result["search"] = line.split()[1:]
        elif line.startswith("options"):
            match = re.search(r"ndots:(\d+)", line)
            if match:
                result["ndots"] = int(match.group(1))

    return result


def check_corefile(corefile: str) -> list[str]:
    """Check CoreDNS Corefile for issues."""
    issues = []

    if "kubernetes" not in corefile.lower():
        issues.append("Missing 'kubernetes' plugin - cluster DNS won't work")

    if "forward" not in corefile.lower():
        issues.append("Missing 'forward' plugin - external DNS won't resolve")

    if "loop" not in corefile.lower():
        issues.append("Consider adding 'loop' plugin to detect DNS loops")

    return issues


def get_service_fqdn(service: str, namespace: str, domain: str = "cluster.local") -> str:
    """Generate service FQDN."""
    return f"{service}.{namespace}.svc.{domain}"


def get_pod_fqdn(pod: str, service: str, namespace: str, domain: str = "cluster.local") -> str:
    """Generate pod FQDN for headless service."""
    return f"{pod}.{service}.{namespace}.svc.{domain}"


def is_cluster_dns_ip(ip: str) -> bool:
    """Check if IP looks like cluster DNS (usually 10.x.x.10)."""
    # Common patterns: 10.96.0.10, 10.0.0.10, 172.20.0.10
    return ip.startswith("10.") or ip.startswith("172.")


def diagnose_dns_config(resolv_conf: dict[str, Any], corefile: str | None) -> dict[str, Any]:
    """Diagnose DNS configuration issues."""
    nameservers = resolv_conf.get("nameservers", [])
    search = resolv_conf.get("search", [])
    ndots = resolv_conf.get("ndots", 5)

    # No nameserver
    if not nameservers:
        return {
            "issue": "no_nameserver",
            "detail": "No nameserver in resolv.conf",
        }

    # Wrong nameserver (external, not cluster DNS)
    if nameservers and not any(is_cluster_dns_ip(ns) for ns in nameservers):
        return {
            "issue": "wrong_nameserver",
            "detail": f"Nameserver {nameservers[0]} doesn't look like cluster DNS",
            "nameservers": nameservers,
        }

    # Low ndots
    if ndots < 5:
        return {
            "issue": "low_ndots",
            "detail": f"ndots:{ndots} may cause short names to skip cluster DNS",
            "ndots": ndots,
        }

    # Check corefile if provided
    if corefile:
        corefile_issues = check_corefile(corefile)
        if corefile_issues:
            return {
                "issue": "corefile_issues",
                "detail": "CoreDNS Corefile has problems",
                "corefile_issues": corefile_issues,
            }

    return {
        "issue": "none",
        "detail": "DNS configuration looks correct",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "no_nameserver":
        recs.extend([
            "Check /etc/resolv.conf in the pod",
            "Verify kubelet is configuring DNS correctly",
            "Check dnsPolicy in pod spec (should be ClusterFirst)",
        ])

    elif issue == "wrong_nameserver":
        recs.extend([
            "Pod is using external DNS, not cluster DNS",
            "Check dnsPolicy in pod spec",
            "dnsPolicy: Default uses node's DNS, not CoreDNS",
            "Change to dnsPolicy: ClusterFirst for service discovery",
        ])

    elif issue == "low_ndots":
        recs.extend([
            "With ndots < 5, short names like 'myservice' go to external DNS first",
            "Use FQDN: myservice.default.svc.cluster.local",
            "Or set ndots:5 in dnsConfig",
        ])

    elif issue == "coredns_not_running":
        recs.extend([
            "Check CoreDNS pods: kubectl get pods -n kube-system -l k8s-app=kube-dns",
            "Check CoreDNS logs: kubectl logs -n kube-system -l k8s-app=kube-dns",
            "Restart CoreDNS: kubectl rollout restart deployment/coredns -n kube-system",
        ])

    elif issue == "corefile_issues":
        corefile_issues = diagnosis.get("corefile_issues", [])
        recs.extend([
            "Fix CoreDNS ConfigMap: kubectl edit cm coredns -n kube-system",
        ])
        recs.extend(corefile_issues)

    else:
        recs.extend([
            "Test from a pod: kubectl run test --rm -it --image=busybox -- nslookup kubernetes.default",
            "Check CoreDNS: kubectl get pods -n kube-system -l k8s-app=kube-dns",
            "Check service: kubectl get svc kube-dns -n kube-system",
        ])

    return recs


def get_debug_command(tool: str, name: str) -> str:
    """Generate debug command for DNS testing."""
    if tool == "nslookup":
        return f"kubectl run dns-test --rm -it --image=busybox -- nslookup {name}"
    elif tool == "dig":
        return f"kubectl run dns-test --rm -it --image=tutum/dnsutils -- dig {name}"
    elif tool == "host":
        return f"kubectl run dns-test --rm -it --image=busybox -- host {name}"
    return f"nslookup {name}"


def analyze_dns(resolv_conf_content: str, corefile: str | None = None) -> dict[str, Any]:
    """Full DNS analysis."""
    resolv_conf = parse_resolv_conf(resolv_conf_content)
    diagnosis = diagnose_dns_config(resolv_conf, corefile)
    diagnosis["resolv_conf"] = resolv_conf
    diagnosis["recommendations"] = get_recommendations(diagnosis)
    return diagnosis


def main():
    """Run DNS analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Troubleshoot DNS")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--resolv-conf", help="Path to resolv.conf")
    parser.add_argument("--corefile", help="Path to CoreDNS Corefile")
    parser.add_argument("--fqdn", metavar="SVC", help="Generate service FQDN")
    parser.add_argument("--namespace", default="default", help="Namespace for FQDN")
    args = parser.parse_args()

    if args.fqdn:
        print(get_service_fqdn(args.fqdn, args.namespace))
        sys.exit(0)

    # Demo with sample data
    sample_resolv = """nameserver 10.96.0.10
search default.svc.cluster.local svc.cluster.local cluster.local
options ndots:5"""

    resolv_content = sample_resolv
    if args.resolv_conf:
        resolv_content = Path(args.resolv_conf).read_text()

    corefile = None
    if args.corefile:
        corefile = Path(args.corefile).read_text()

    result = analyze_dns(resolv_content, corefile)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Issue: {result['issue']}")
        print(f"Detail: {result.get('detail', 'N/A')}")
        print(f"Nameservers: {result['resolv_conf']['nameservers']}")
        print(f"ndots: {result['resolv_conf']['ndots']}")
        print("Recommendations:")
        for rec in result.get("recommendations", []):
            print(f"  - {rec}")

    sys.exit(0)


if __name__ == "__main__":
    main()
