"""Policy check for sandboxes that run agent-written code. Status: unit tested.
Reads Pods, Sandboxes and SandboxTemplates (the pod spec at spec.podTemplate.spec) and the namespace's
NetworkPolicies, and returns every rule broken. Same rules a Kyverno or Gatekeeper policy would enforce
at admission; this version runs in CI before anything reaches a cluster.

  python3 security/agent-sandbox/check_sandbox.py security/agent-sandbox/manifests/*.yaml
"""

import sys

SANDBOX_RUNTIMES = {"gvisor", "kata", "kata-qemu", "kata-clh"}
HOST_FIELDS = ("hostNetwork", "hostPID", "hostIPC")


def _pod_spec(doc):
    kind = doc.get("kind")
    if kind == "Pod":
        return doc.get("spec", {})
    if kind in ("Sandbox", "SandboxTemplate"):
        return doc.get("spec", {}).get("podTemplate", {}).get("spec")
    return None


def _check_pod(name, pod):
    out = []
    if pod.get("runtimeClassName") not in SANDBOX_RUNTIMES:
        out.append(f"{name}: runtimeClassName must be one of {sorted(SANDBOX_RUNTIMES)}")
    if pod.get("automountServiceAccountToken") is not False:
        out.append(f"{name}: set automountServiceAccountToken: false (no service account token in the sandbox)")
    for f in HOST_FIELDS:
        if pod.get(f):
            out.append(f"{name}: {f} is not allowed")
    for v in pod.get("volumes", []):
        if "hostPath" in v:
            out.append(f"{name}: hostPath volume {v.get('name')} is not allowed")
    if not pod.get("securityContext", {}).get("runAsNonRoot"):
        out.append(f"{name}: pod securityContext.runAsNonRoot must be true")
    for ctr in pod.get("containers", []) + pod.get("initContainers", []):
        cn = f"{name}/{ctr.get('name')}"
        sc = ctr.get("securityContext", {})
        if sc.get("allowPrivilegeEscalation") is not False:
            out.append(f"{cn}: allowPrivilegeEscalation must be false (privilege escalation)")
        if sc.get("readOnlyRootFilesystem") is not True:
            out.append(f"{cn}: readOnlyRootFilesystem must be true")
        if "ALL" not in sc.get("capabilities", {}).get("drop", []):
            out.append(f"{cn}: capabilities must drop ALL")
        if sc.get("privileged"):
            out.append(f"{cn}: privileged is not allowed")
        limits = ctr.get("resources", {}).get("limits", {})
        for r in ("cpu", "memory"):
            if r not in limits:
                out.append(f"{cn}: set a {r} limit")
    return out


def _denies_egress(policy):
    spec = policy.get("spec", {})
    return (spec.get("podSelector") == {} and "Egress" in spec.get("policyTypes", [])
            and not spec.get("egress"))


def check(docs):
    findings, namespaces, deny = [], set(), set()
    for d in docs:
        if not d:
            continue
        ns = d.get("metadata", {}).get("namespace", "default")
        if d.get("kind") == "NetworkPolicy" and _denies_egress(d):
            deny.add(ns)
        pod = _pod_spec(d)
        if pod is not None:
            namespaces.add(ns)
            findings += _check_pod(f"{d['kind']} {d.get('metadata', {}).get('name', '?')}", pod)
    for ns in sorted(namespaces - deny):
        findings.append(f"namespace {ns}: no default-deny egress NetworkPolicy (podSelector {{}}, Egress, no rules)")
    return findings


if __name__ == "__main__":
    import yaml

    all_docs = []
    for path in sys.argv[1:]:
        with open(path) as f:
            all_docs += list(yaml.safe_load_all(f))
    found = check(all_docs)
    print("\n".join(found) or "OK: every sandbox passes")
    sys.exit(1 if found else 0)
