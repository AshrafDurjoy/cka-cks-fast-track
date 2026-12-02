#!/usr/bin/env python3
"""
Certificate/TLS Troubleshooter for Kubernetes

Diagnoses certificate issues:
- Expired certificates (kubeadm, kubelet, etcd)
- Unknown CA errors
- TLS handshake failures
- Certificate rotation issues

Sources (snippets):
- kubeadm client certificates expire after 1 year
- CAs get 10 years, leaf certs get 1 year
- kubeadm certs check-expiration shows all cert status
- x509 errors mean certificate issues

Status: not run (needs cluster for real certificate checks)
"""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any


PKI_PATH = "/etc/kubernetes/pki"


# Kubeadm certificate names and their files
KUBEADM_CERTS = {
    "admin.conf": "admin.conf client certificate",
    "apiserver": "apiserver.crt",
    "apiserver-kubelet-client": "apiserver-kubelet-client.crt",
    "controller-manager.conf": "controller-manager client certificate",
    "front-proxy-client": "front-proxy-client.crt",
    "scheduler.conf": "scheduler client certificate",
    "etcd/healthcheck-client": "etcd/healthcheck-client.crt",
    "etcd/peer": "etcd/peer.crt",
    "etcd/server": "etcd/server.crt",
}


COMPONENT_CERTS = {
    "kube-apiserver": ["apiserver.crt", "apiserver-kubelet-client.crt"],
    "kube-controller-manager": ["controller-manager.conf"],
    "kube-scheduler": ["scheduler.conf"],
    "etcd": ["server.crt", "peer.crt", "healthcheck-client.crt"],
    "kubelet": ["kubelet-client-current.pem"],
}


def check_cert_status(expiry_date: datetime) -> dict[str, Any]:
    """Check certificate status based on expiry date."""
    now = datetime.now()
    days_remaining = (expiry_date - now).days

    if days_remaining < 0:
        return {
            "status": "expired",
            "days_remaining": days_remaining,
            "detail": f"Certificate expired {-days_remaining} days ago",
        }
    elif days_remaining < 7:
        return {
            "status": "critical",
            "days_remaining": days_remaining,
            "detail": f"Certificate expires in {days_remaining} days",
        }
    elif days_remaining < 30:
        return {
            "status": "warning",
            "days_remaining": days_remaining,
            "detail": f"Certificate expires in {days_remaining} days",
        }
    else:
        return {
            "status": "valid",
            "days_remaining": days_remaining,
            "detail": f"Certificate valid for {days_remaining} more days",
        }


def parse_kubeadm_certs_output(output: str) -> list[dict[str, str]]:
    """Parse kubeadm certs check-expiration output."""
    certs = []
    lines = output.strip().split("\n")

    for line in lines:
        # Skip header and empty lines
        if not line.strip() or "CERTIFICATE" in line or "---" in line:
            continue

        parts = line.split()
        if len(parts) >= 3:
            name = parts[0]
            # Find residual time (e.g., "364d" or "invalid")
            residual = ""
            for part in parts:
                if part.endswith("d") or part.endswith("h") or part == "invalid":
                    residual = part
                    break

            certs.append({
                "name": name,
                "residual": residual,
                "raw": line.strip(),
            })

    return certs


def get_component_certs(component: str) -> list[str]:
    """Get certificates used by a Kubernetes component."""
    return COMPONENT_CERTS.get(component, [])


def get_cert_path(cert_name: str) -> str:
    """Get full path to a certificate file."""
    if cert_name.startswith("etcd/"):
        return f"{PKI_PATH}/{cert_name}"
    return f"{PKI_PATH}/{cert_name}"


def diagnose_cert_error(error_message: str) -> dict[str, Any]:
    """Diagnose certificate error from error message."""
    error_lower = error_message.lower()

    if "expired" in error_lower or "not yet valid" in error_lower:
        return {
            "issue": "expired",
            "detail": "Certificate has expired or is not yet valid",
        }

    if "unknown authority" in error_lower or "signed by unknown" in error_lower:
        return {
            "issue": "unknown_ca",
            "detail": "Certificate signed by unknown CA (kubeconfig outdated)",
        }

    if "handshake" in error_lower:
        return {
            "issue": "tls_handshake",
            "detail": "TLS handshake failed (connectivity or cert mismatch)",
        }

    if "certificate required" in error_lower:
        return {
            "issue": "missing_cert",
            "detail": "Client certificate required but not provided",
        }

    if "bad certificate" in error_lower:
        return {
            "issue": "bad_cert",
            "detail": "Certificate rejected by server",
        }

    return {
        "issue": "unknown",
        "detail": "Unknown certificate error",
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "expired":
        recs.extend([
            "Certificate has expired and needs renewal",
            "Check expiry: kubeadm certs check-expiration",
            "Renew all: kubeadm certs renew all",
            "Restart static pods after renewal",
            "Update kubeconfig: cp /etc/kubernetes/admin.conf ~/.kube/config",
        ])

    elif issue == "unknown_ca":
        recs.extend([
            "kubeconfig has outdated CA certificate",
            "Copy fresh kubeconfig: cp /etc/kubernetes/admin.conf ~/.kube/config",
            "Or regenerate: kubeadm kubeconfig user --client-name=admin",
            "Check CA cert: openssl x509 -in /etc/kubernetes/pki/ca.crt -text",
        ])

    elif issue == "tls_handshake":
        recs.extend([
            "TLS handshake failure may indicate:",
            "1. Network connectivity issues",
            "2. Certificate/key mismatch",
            "3. Firewall blocking TLS traffic",
            "Check network: nc -zv <api-server> 6443",
        ])

    elif issue == "missing_cert":
        recs.extend([
            "Client certificate required",
            "Ensure kubeconfig has client-certificate-data",
            "Or ensure KUBECONFIG points to valid config",
        ])

    else:
        recs.extend([
            "kubeadm certs check-expiration  # Check all certs",
            "kubeadm certs renew <cert>      # Renew specific cert",
            "kubeadm certs renew all         # Renew all certs",
        ])

    return recs


def analyze_certificates(certs_output: str = "") -> dict[str, Any]:
    """Full certificate analysis."""
    result = {
        "expired": [],
        "critical": [],
        "warning": [],
        "valid": [],
        "recommendations": [],
    }

    if certs_output:
        certs = parse_kubeadm_certs_output(certs_output)
        for cert in certs:
            residual = cert.get("residual", "")
            if residual == "invalid" or "-" in residual:
                result["expired"].append(cert["name"])
            elif residual.endswith("d"):
                days = int(residual.rstrip("d"))
                if days < 7:
                    result["critical"].append(cert["name"])
                elif days < 30:
                    result["warning"].append(cert["name"])
                else:
                    result["valid"].append(cert["name"])

    if result["expired"]:
        result["recommendations"].extend([
            "URGENT: Expired certificates found",
            "Run: kubeadm certs renew all",
        ])
    elif result["critical"]:
        result["recommendations"].extend([
            "CRITICAL: Certificates expiring within 7 days",
            "Schedule renewal: kubeadm certs renew all",
        ])

    return result


def main():
    """Run certificate troubleshooter from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Kubernetes certificate troubleshooter")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--error", type=str, help="Diagnose error message")
    parser.add_argument("--days", type=int, help="Check cert expiring in N days")
    args = parser.parse_args()

    if args.error:
        diag = diagnose_cert_error(args.error)
        diag["recommendations"] = get_recommendations(diag)
        if args.json:
            print(json.dumps(diag, indent=2))
        else:
            print(f"Issue: {diag['issue']}")
            print(f"Detail: {diag['detail']}")
            print("Recommendations:")
            for rec in diag["recommendations"]:
                print(f"  - {rec}")
        sys.exit(0)

    if args.days is not None:
        expiry = datetime.now() + timedelta(days=args.days)
        status = check_cert_status(expiry)
        if args.json:
            print(json.dumps(status, indent=2))
        else:
            print(f"Status: {status['status']}")
            print(f"Detail: {status['detail']}")
        sys.exit(0)

    # Demo mode
    sample_output = """
CERTIFICATE                EXPIRES                  RESIDUAL TIME
admin.conf                 Nov 30, 2027 12:00 UTC   364d
apiserver                  Nov 30, 2027 12:00 UTC   364d
"""
    result = analyze_certificates(sample_output)
    result["recommendations"] = ["All certificates valid (demo data)"]

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print("Certificate Analysis (demo):")
        print(f"  Expired: {len(result['expired'])}")
        print(f"  Critical: {len(result['critical'])}")
        print(f"  Warning: {len(result['warning'])}")
        print(f"  Valid: {len(result['valid'])}")

    sys.exit(0)


if __name__ == "__main__":
    main()
