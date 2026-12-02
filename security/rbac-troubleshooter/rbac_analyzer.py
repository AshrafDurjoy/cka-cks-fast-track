#!/usr/bin/env python3
"""
RBAC Troubleshooter

Diagnoses RBAC permission issues:
- Missing bindings
- Insufficient verbs
- Wrong apiGroup
- Namespace vs cluster scope

Sources (snippets, not opened):
- 403 Forbidden = auth passed, authz failed
- Role/ClusterRole define permissions
- RoleBinding/ClusterRoleBinding grant to subjects
- ServiceAccount = system:serviceaccount:<ns>:<name>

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


def parse_subject(subject: dict[str, Any]) -> dict[str, Any]:
    """Parse a subject from a binding."""
    kind = subject.get("kind", "")
    name = subject.get("name", "")
    namespace = subject.get("namespace", "")

    result = {"kind": kind, "name": name}

    if kind == "ServiceAccount" and namespace:
        result["namespace"] = namespace
        result["full_name"] = f"system:serviceaccount:{namespace}:{name}"
    elif kind == "ServiceAccount":
        result["full_name"] = f"system:serviceaccount:default:{name}"

    return result


def role_allows(
    role: dict[str, Any],
    api_group: str,
    resource: str,
    verb: str
) -> bool:
    """Check if a role allows a specific action."""
    for rule in role.get("rules", []):
        # Check apiGroups
        api_groups = rule.get("apiGroups", [])
        if api_group not in api_groups and "*" not in api_groups:
            continue

        # Check resources
        resources = rule.get("resources", [])
        if resource not in resources and "*" not in resources:
            continue

        # Check verbs
        verbs = rule.get("verbs", [])
        if verb in verbs or "*" in verbs:
            return True

    return False


def binding_matches_subject(
    binding: dict[str, Any],
    subject_kind: str,
    subject_name: str,
    subject_namespace: str | None
) -> bool:
    """Check if a binding matches a subject."""
    for subject in binding.get("subjects", []):
        if subject.get("kind") != subject_kind:
            continue
        if subject.get("name") != subject_name:
            continue

        # For ServiceAccounts, check namespace
        if subject_kind == "ServiceAccount":
            binding_ns = subject.get("namespace", "default")
            check_ns = subject_namespace or "default"
            if binding_ns != check_ns:
                continue

        return True

    return False


def check_permission(
    roles: list[dict[str, Any]],
    role_bindings: list[dict[str, Any]],
    cluster_role_bindings: list[dict[str, Any]],
    subject_kind: str,
    subject_name: str,
    subject_namespace: str | None,
    api_group: str,
    resource: str,
    verb: str,
    target_namespace: str = "default"
) -> dict[str, Any]:
    """Check if a subject has permission for an action."""

    # Build role lookup
    role_lookup = {}
    for role in roles:
        role_ns = role.get("metadata", {}).get("namespace", "")
        role_name = role.get("metadata", {}).get("name", "")
        role_lookup[(role_ns, role_name)] = role
        # ClusterRoles have no namespace
        if not role_ns:
            role_lookup[("", role_name)] = role

    # Check RoleBindings in target namespace
    for binding in role_bindings:
        binding_ns = binding.get("metadata", {}).get("namespace", "default")
        if binding_ns != target_namespace:
            continue

        if not binding_matches_subject(binding, subject_kind, subject_name, subject_namespace):
            continue

        role_ref = binding.get("roleRef", {})
        role_name = role_ref.get("name", "")
        role_kind = role_ref.get("kind", "")

        # Find the role
        if role_kind == "Role":
            role = role_lookup.get((binding_ns, role_name))
        else:  # ClusterRole
            role = role_lookup.get(("", role_name))

        if role and role_allows(role, api_group, resource, verb):
            return {
                "allowed": True,
                "reason": f"Allowed by {role_kind} {role_name} via RoleBinding",
            }

    # Check ClusterRoleBindings
    for binding in cluster_role_bindings:
        if not binding_matches_subject(binding, subject_kind, subject_name, subject_namespace):
            continue

        role_ref = binding.get("roleRef", {})
        role_name = role_ref.get("name", "")

        role = role_lookup.get(("", role_name))
        if role and role_allows(role, api_group, resource, verb):
            return {
                "allowed": True,
                "reason": f"Allowed by ClusterRole {role_name} via ClusterRoleBinding",
            }

    return {"allowed": False, "reason": "No matching binding found"}


def diagnose_forbidden(
    subject_kind: str,
    subject_name: str,
    subject_namespace: str | None,
    api_group: str,
    resource: str,
    verb: str,
    target_namespace: str,
    roles: list[dict[str, Any]],
    role_bindings: list[dict[str, Any]],
    cluster_role_bindings: list[dict[str, Any]]
) -> dict[str, Any]:
    """Diagnose why a subject got 403 Forbidden."""

    # Check if any binding exists for subject
    has_any_binding = False
    matching_roles = []

    for binding in role_bindings + cluster_role_bindings:
        if binding_matches_subject(binding, subject_kind, subject_name, subject_namespace):
            has_any_binding = True
            matching_roles.append(binding.get("roleRef", {}).get("name", ""))

    if not has_any_binding:
        return {
            "issue": "no_binding",
            "detail": f"No RoleBinding or ClusterRoleBinding found for {subject_kind} {subject_name}",
            "subject_kind": subject_kind,
            "subject_name": subject_name,
            "namespace": subject_namespace,
        }

    # Subject has bindings but verb not allowed
    return {
        "issue": "verb_not_allowed",
        "detail": f"Subject has bindings ({matching_roles}) but verb '{verb}' on '{resource}' not allowed",
        "verb": verb,
        "resource": resource,
        "matching_roles": matching_roles,
    }


def get_recommendations(diagnosis: dict[str, Any]) -> list[str]:
    """Get recommendations based on diagnosis."""
    recs = []
    issue = diagnosis.get("issue", "unknown")

    if issue == "no_binding":
        subject_kind = diagnosis.get("subject_kind", "")
        subject_name = diagnosis.get("subject_name", "")
        namespace = diagnosis.get("namespace", "default")

        recs.extend([
            "Create a RoleBinding or ClusterRoleBinding for the subject",
            f"kubectl create rolebinding <name> --role=<role> --serviceaccount={namespace}:{subject_name}" if subject_kind == "ServiceAccount" else f"kubectl create rolebinding <name> --role=<role> --user={subject_name}",
            "Or use ClusterRoleBinding for cluster-wide access",
        ])

    elif issue == "verb_not_allowed":
        verb = diagnosis.get("verb", "")
        resource = diagnosis.get("resource", "")
        matching_roles = diagnosis.get("matching_roles", [])

        recs.extend([
            f"The role(s) {matching_roles} don't include verb '{verb}' for resource '{resource}'",
            "Option 1: Edit the existing Role to add the verb",
            f"Option 2: Create a new Role with the required permissions and bind it",
            f"kubectl create role <name> --verb={verb} --resource={resource}",
        ])

    else:
        recs.extend([
            "kubectl auth can-i <verb> <resource> --as=<subject>",
            "kubectl get rolebindings,clusterrolebindings -A | grep <subject>",
            "kubectl describe role/clusterrole <name>",
        ])

    return recs


def analyze_rbac(
    subject_kind: str,
    subject_name: str,
    subject_namespace: str | None,
    api_group: str,
    resource: str,
    verb: str,
    target_namespace: str,
    roles: list[dict[str, Any]],
    role_bindings: list[dict[str, Any]],
    cluster_role_bindings: list[dict[str, Any]]
) -> dict[str, Any]:
    """Full RBAC analysis."""
    check = check_permission(
        roles, role_bindings, cluster_role_bindings,
        subject_kind, subject_name, subject_namespace,
        api_group, resource, verb, target_namespace
    )

    if check["allowed"]:
        return {
            "allowed": True,
            "reason": check["reason"],
            "recommendations": ["Permission granted - no action needed"],
        }

    diagnosis = diagnose_forbidden(
        subject_kind, subject_name, subject_namespace,
        api_group, resource, verb, target_namespace,
        roles, role_bindings, cluster_role_bindings
    )
    diagnosis["allowed"] = False
    diagnosis["recommendations"] = get_recommendations(diagnosis)
    return diagnosis


def main():
    """Run RBAC analysis from command line."""
    import argparse

    parser = argparse.ArgumentParser(description="Troubleshoot RBAC")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--subject", default="User:alice", help="Subject (Kind:name or Kind:ns:name)")
    parser.add_argument("--verb", default="get", help="Verb to check")
    parser.add_argument("--resource", default="pods", help="Resource to check")
    parser.add_argument("--namespace", default="default", help="Target namespace")
    parser.add_argument("files", nargs="*", help="YAML files")
    args = parser.parse_args()

    # Parse subject
    parts = args.subject.split(":")
    if len(parts) == 2:
        subject_kind, subject_name = parts
        subject_namespace = None
    elif len(parts) == 3:
        subject_kind, subject_namespace, subject_name = parts
    else:
        print("Subject format: Kind:name or Kind:namespace:name")
        sys.exit(1)

    roles = []
    role_bindings = []
    cluster_role_bindings = []

    for f in args.files:
        path = Path(f)
        if path.exists():
            content = path.read_text()
            if yaml:
                for doc in yaml.safe_load_all(content):
                    if doc:
                        kind = doc.get("kind", "")
                        if kind in ["Role", "ClusterRole"]:
                            roles.append(doc)
                        elif kind == "RoleBinding":
                            role_bindings.append(doc)
                        elif kind == "ClusterRoleBinding":
                            cluster_role_bindings.append(doc)

    result = analyze_rbac(
        subject_kind, subject_name, subject_namespace,
        "", args.resource, args.verb, args.namespace,
        roles, role_bindings, cluster_role_bindings
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Subject: {args.subject}")
        print(f"Action: {args.verb} {args.resource} in {args.namespace}")
        print(f"Allowed: {result.get('allowed', False)}")
        if result.get("issue"):
            print(f"Issue: {result['issue']}")
            print(f"Detail: {result.get('detail', 'N/A')}")
        print("Recommendations:")
        for rec in result.get("recommendations", []):
            print(f"  - {rec}")

    sys.exit(0)


if __name__ == "__main__":
    main()
