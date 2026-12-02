#!/usr/bin/env python3
"""
Ingress Troubleshooter

Diagnoses Ingress issues:
- Missing backend services
- Port mismatches
- TLS configuration errors
- IngressClass issues
- Path routing problems

Sources (snippets, not opened):
- 404: path not matched or no default backend
- 503: backend service has no healthy pods
- 502: backend pod returned bad response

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


def validate_ingress(ingress: dict[str, Any]) -> list[str]:
    """Validate ingress structure."""
    issues = []
    spec = ingress.get("spec", {})
    rules = spec.get("rules", [])

    if not rules and not spec.get("defaultBackend"):
        issues.append("Ingress has no rules and no defaultBackend")

    for i, rule in enumerate(rules):
        http = rule.get("http", {})
        paths = http.get("paths", [])

        if not paths:
            issues.append(f"Rule {i}: no paths defined")

        for j, path in enumerate(paths):
            backend = path.get("backend", {})
            if not backend:
                issues.append(f"Rule {i} path {j}: no backend defined")
            else:
                svc = backend.get("service", {})
                if not svc.get("name"):
                    issues.append(f"Rule {i} path {j}: backend has no service name")

    return issues


def check_backend_services(
    ingress: dict[str, Any],
    services: list[dict[str, Any]]
) -> list[str]:
    """Check that backend services exist and have matching ports."""
    issues = []
    ns = ingress.get("metadata", {}).get("namespace", "default")

    # Build service lookup
    svc_lookup = {}
    for svc in services:
        svc_ns = svc.get("metadata", {}).get("namespace", "default")
        svc_name = svc.get("metadata", {}).get("name", "")
        svc_ports = [p.get("port") for p in svc.get("spec", {}).get("ports", [])]
        svc_lookup[(svc_ns, svc_name)] = svc_ports

    # Check each backend
    rules = ingress.get("spec", {}).get("rules", [])
    for rule in rules:
        for path in rule.get("http", {}).get("paths", []):
            backend = path.get("backend", {})
            svc = backend.get("service", {})
            svc_name = svc.get("name", "")
            port = svc.get("port", {})
            port_num = port.get("number")
            port_name = port.get("name")

            if not svc_name:
                continue

            # Check service exists
            if (ns, svc_name) not in svc_lookup:
                issues.append(f"Service {svc_name} not found in namespace {ns}")
                continue

            # Check port
            svc_ports = svc_lookup[(ns, svc_name)]
            if port_num and port_num not in svc_ports:
                issues.append(f"Service {svc_name} has no port {port_num} (available: {svc_ports})")

    return issues


def check_tls_config(
    ingress: dict[str, Any],
    secrets: list[dict[str, Any]]
) -> list[str]:
    """Check TLS configuration."""
    issues = []
    ns = ingress.get("metadata", {}).get("namespace", "default")
    tls_configs = ingress.get("spec", {}).get("tls", [])
    rules = ingress.get("spec", {}).get("rules", [])
    rule_hosts = {r.get("host") for r in rules if r.get("host")}

    # Build secret lookup
    secret_lookup = {}
    for secret in secrets:
        sec_ns = secret.get("metadata", {}).get("namespace", "default")
        sec_name = secret.get("metadata", {}).get("name", "")
        sec_type = secret.get("type", "")
        secret_lookup[(sec_ns, sec_name)] = sec_type

    for tls in tls_configs:
        secret_name = tls.get("secretName", "")
        hosts = tls.get("hosts", [])

        # Check secret exists
        if secret_name and (ns, secret_name) not in secret_lookup:
            issues.append(f"TLS secret {secret_name} not found in namespace {ns}")
        elif secret_name:
            sec_type = secret_lookup.get((ns, secret_name), "")
            if sec_type and sec_type != "kubernetes.io/tls":
                issues.append(f"Secret {secret_name} is not type kubernetes.io/tls")

        # Check hosts match rules
        for host in hosts:
            if rule_hosts and host not in rule_hosts:
                issues.append(f"TLS host {host} not in any rule (rules: {rule_hosts})")

    return issues


def check_ingress_class(
    ingress: dict[str, Any],
    classes: list[dict[str, Any]]
) -> list[str]:
    """Check IngressClass configuration."""
    issues = []
    class_name = ingress.get("spec", {}).get("ingressClassName")

    if not class_name:
        # Check for annotation (deprecated but still used)
        annotations = ingress.get("metadata", {}).get("annotations", {})
        class_name = annotations.get("kubernetes.io/ingress.class")

    if class_name:
        class_names = [c.get("metadata", {}).get("name") for c in classes]
        if class_name not in class_names:
            issues.append(f"IngressClass {class_name} not found (available: {class_names})")

    return issues


def diagnose_error_code(code: int) -> str:
    """Diagnose common HTTP error codes from ingress."""
    if code == 404:
        return "404: Path not matched - check path/pathType, host header, or define defaultBackend"
    elif code == 503:
        return "503: No healthy backend - check Service endpoints, pod readiness, port mapping"
    elif code == 502:
        return "502: Bad gateway - pod returned error or crashed, check pod logs"
    elif code == 504:
        return "504: Gateway timeout - backend too slow, check pod resources and timeouts"
    else:
        return f"{code}: Check ingress controller logs for details"


def get_recommendations(issues: list[str]) -> list[str]:
    """Get fix recommendations based on issues."""
    recs = []

    for issue in issues:
        issue_lower = issue.lower()

        if "not found" in issue_lower and "service" in issue_lower:
            recs.append("kubectl get svc -n <namespace>")
            recs.append("Check service name spelling and namespace")

        if "port" in issue_lower:
            recs.append("kubectl get svc <name> -o yaml | grep port")
            recs.append("Ensure ingress backend port matches service port")

        if "secret" in issue_lower or "tls" in issue_lower:
            recs.append("kubectl get secret -n <namespace>")
            recs.append("kubectl create secret tls <name> --cert=<path> --key=<path>")

        if "class" in issue_lower:
            recs.append("kubectl get ingressclass")
            recs.append("Check if ingress controller is installed")

        if "path" in issue_lower or "backend" in issue_lower:
            recs.append("kubectl describe ingress <name>")
            recs.append("Check pathType: Prefix vs Exact vs ImplementationSpecific")

    if not recs:
        recs = [
            "kubectl describe ingress <name>",
            "kubectl get endpoints <backend-service>",
            "kubectl logs -n <ingress-ns> <controller-pod>",
        ]

    return list(dict.fromkeys(recs))  # Dedupe preserving order


def analyze_ingress(
    ingress: dict[str, Any],
    services: list[dict[str, Any]] = None,
    secrets: list[dict[str, Any]] = None,
    classes: list[dict[str, Any]] = None
) -> dict[str, Any]:
    """Analyze ingress and return diagnosis."""
    name = ingress.get("metadata", {}).get("name", "unknown")
    ns = ingress.get("metadata", {}).get("namespace", "default")

    all_issues = []

    # Basic validation
    all_issues.extend(validate_ingress(ingress))

    # Check backends
    if services is not None:
        all_issues.extend(check_backend_services(ingress, services))

    # Check TLS
    if secrets is not None:
        all_issues.extend(check_tls_config(ingress, secrets))

    # Check class
    if classes is not None:
        all_issues.extend(check_ingress_class(ingress, classes))

    return {
        "ingress": f"{ns}/{name}",
        "issues": all_issues,
        "has_problems": len(all_issues) > 0,
        "recommendations": get_recommendations(all_issues),
    }


def main():
    """Run ingress analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Troubleshoot Ingress")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--error", type=int, help="Diagnose HTTP error code")
    parser.add_argument("files", nargs="*", help="YAML files")
    args = parser.parse_args()

    if args.error:
        print(diagnose_error_code(args.error))
        sys.exit(0)

    ingresses = []
    services = []
    secrets = []
    classes = []

    for f in args.files:
        path = Path(f)
        if path.exists():
            content = path.read_text()
            if yaml:
                for doc in yaml.safe_load_all(content):
                    if doc:
                        kind = doc.get("kind", "")
                        if kind == "Ingress":
                            ingresses.append(doc)
                        elif kind == "Service":
                            services.append(doc)
                        elif kind == "Secret":
                            secrets.append(doc)
                        elif kind == "IngressClass":
                            classes.append(doc)

    if not ingresses:
        print("No ingresses found")
        sys.exit(0)

    results = []
    for ingress in ingresses:
        diagnosis = analyze_ingress(ingress, services, secrets, classes)
        results.append(diagnosis)

    if args.json:
        print(json.dumps({"diagnoses": results}, indent=2))
    else:
        for diag in results:
            print(f"Ingress: {diag['ingress']}")
            if diag["issues"]:
                print("  Issues:")
                for issue in diag["issues"]:
                    print(f"    - {issue}")
            else:
                print("  Issues: None found")
            print("  Recommendations:")
            for rec in diag["recommendations"]:
                print(f"    - {rec}")
            print()

    sys.exit(0)


if __name__ == "__main__":
    main()
