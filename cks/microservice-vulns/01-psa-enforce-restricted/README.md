# 01. Enforce the restricted Pod Security Standard and fix a deployment

Lab: kind-cks
Status: not run

## Scenario

Namespace `cks-mv-01` runs a Deployment called `web` (2 replicas, `busybox:1.36.1`). It was written with no `securityContext`, so it runs as root with default capabilities.

Your task:

1. Make the namespace enforce the `restricted` Pod Security Standard, pinned to the cluster minor version.
2. Fix `web` so both replicas run under `restricted`.
3. Prove that a non-compliant pod is now rejected.

## Solution

```bash
# Status: not run
NS=cks-mv-01
kubectl --context kind-cks label ns $NS --overwrite \
  pod-security.kubernetes.io/enforce=restricted \
  pod-security.kubernetes.io/enforce-version=v1.34

# Existing pods keep running. A rollout creates new pods, which are now rejected:
kubectl --context kind-cks -n $NS rollout restart deploy/web
kubectl --context kind-cks -n $NS get events --field-selector reason=FailedCreate | tail -3

# Fix the pod template (full manifest in solution.sh)
kubectl --context kind-cks -n $NS patch deploy web --type=strategic -p '
spec:
  template:
    spec:
      securityContext:
        runAsNonRoot: true
        runAsUser: 10001
        runAsGroup: 10001
        seccompProfile: {type: RuntimeDefault}
      containers:
      - name: web
        securityContext:
          allowPrivilegeEscalation: false
          capabilities: {drop: ["ALL"]}'
kubectl --context kind-cks -n $NS rollout status deploy/web

# Proof: a bare pod with no securityContext is rejected
kubectl --context kind-cks -n $NS run probe --image=busybox:1.36.1 --dry-run=server -- sleep 1
```

Scripts: `./setup.sh`, `./verify.sh`, `./solution.sh`, `./reset.sh`.

## Explanation

Pod Security Admission (PSA) is a built-in admission controller. It reads labels on the namespace and checks every pod against one of three profiles: `privileged` (no checks), `baseline` (blocks known privilege escalations such as `privileged: true`, `hostNetwork`, `hostPath`) and `restricted` (baseline plus hardening).

| Label | What it does |
| --- | --- |
| `pod-security.kubernetes.io/enforce=restricted` | Rejects pods that break the profile. The API call fails. |
| `pod-security.kubernetes.io/enforce-version=v1.34` | Pins the rule set to the 1.34 definition. Without it the value is `latest`, so a cluster upgrade can silently tighten the rules and break deploys. |
| `audit` and `warn` modes | Not used here. See scenario 02. |

Enforcement applies to pods only. A Deployment with a bad template is accepted; the ReplicaSet controller then fails to create pods. That is why you check `FailedCreate` events on the ReplicaSet, not errors on `kubectl apply`. Running pods are never evicted when you add the label.

What `restricted` requires, and the field that satisfies it:

| Check | Field | Why |
| --- | --- | --- |
| Run as non-root | `securityContext.runAsNonRoot: true` | Kubelet refuses to start the container if the effective UID is 0. busybox defaults to root, so you must also set a UID. |
| Non-root UID | `runAsUser: 10001` | Numeric UID, so the kubelet can check it without reading `/etc/passwd`. Above 10000 avoids clashing with host UIDs. |
| No privilege escalation | `allowPrivilegeEscalation: false` | Sets the `no_new_privs` flag, so setuid binaries cannot gain privileges. |
| Drop capabilities | `capabilities.drop: ["ALL"]` | Restricted allows adding back only `NET_BIND_SERVICE`. |
| Seccomp | `seccompProfile.type: RuntimeDefault` | The container runtime default syscall filter. `Localhost` is also allowed. `Unconfined` is not. |
| Volumes | only configMap, secret, emptyDir, projected, downwardAPI, PVC, ephemeral, csi | `hostPath` is blocked. |

Pod-level `securityContext` sets defaults for every container. Container-level fields override them. `allowPrivilegeEscalation` and `capabilities` exist only at container level.

How to check:

- `kubectl get ns cks-mv-01 --show-labels` shows the labels.
- `kubectl -n cks-mv-01 describe rs` shows `violates PodSecurity "restricted:v1.34"` with the exact fields to fix.
- `kubectl run ... --dry-run=server` sends the pod through admission without saving it. This is the fastest test in the exam.

## Break it and redo

```bash
# Status: not run
./reset.sh && ./setup.sh
# Start the stopwatch. Use only kubectl and the docs page "Pod Security Standards".
./verify.sh
```

Target: under 4 minutes. Typing the securityContext from memory is the skill to drill.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

PSA `enforce` is a preventive control, like a Service Control Policy (SCP) that denies an API call before it happens. `audit` and `warn` are detective controls, like an AWS Config rule that flags a non-compliant resource but lets it exist. In a landing zone you would not attach a new deny SCP to the production OU on day one; you would first run the matching Config rule and look at the findings. Pinning `enforce-version` is the same discipline as pinning a Terraform module version in account vending: a platform upgrade must not change guardrail behaviour without a reviewed change. A namespace label per tenant maps to an OU per workload class, for example `acme-prod` (restricted) and `acme-sandbox` (baseline).

## Sources

- Kubernetes docs "Pod Security Standards", "Encrypting Confidential Data at Rest", "Secrets" and multi-tenancy pages (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
