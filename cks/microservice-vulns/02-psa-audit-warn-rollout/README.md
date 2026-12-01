# 02. Roll out Pod Security with audit and warn before enforce

Lab: kind-cks
Status: not run

## Scenario

Namespace `cks-mv-02` runs two Deployments: `frontend` (already hardened) and `legacy-agent` (runs as root, no seccomp). The platform team wants `restricted` enforced, but must not break running workloads on the day the label goes on.

Your task:

1. Find out, without changing anything, which workloads would break under `restricted`.
2. Set the namespace to enforce `baseline` while auditing and warning on `restricted`, all pinned to the cluster minor version.
3. Fix `legacy-agent`.
4. Confirm a dry run of `enforce=restricted` gives no warnings, then enforce `restricted`.

## Solution

```bash
# Status: not run
NS=cks-mv-02
K="kubectl --context kind-cks"

# 1. Dry run on the server. Nothing is saved; warnings list the pods that would fail.
$K label --dry-run=server --overwrite ns $NS pod-security.kubernetes.io/enforce=restricted

# 2. Staged labels
$K label ns $NS --overwrite \
  pod-security.kubernetes.io/enforce=baseline  pod-security.kubernetes.io/enforce-version=v1.34 \
  pod-security.kubernetes.io/audit=restricted  pod-security.kubernetes.io/audit-version=v1.34 \
  pod-security.kubernetes.io/warn=restricted   pod-security.kubernetes.io/warn-version=v1.34

# 3. Fix legacy-agent (full manifest in solution.sh), then
$K -n $NS rollout status deploy/legacy-agent

# 4. Dry run again: no "Warning:" lines means every running pod passes. Then enforce.
$K label --dry-run=server --overwrite ns $NS pod-security.kubernetes.io/enforce=restricted
$K label ns $NS --overwrite pod-security.kubernetes.io/enforce=restricted
```

## Explanation

PSA has three independent modes. Each takes a level (`privileged`, `baseline`, `restricted`) and an optional version.

| Mode | Effect on a violating pod | Where you see it |
| --- | --- | --- |
| `enforce` | Pod is rejected | API error, or `FailedCreate` event on the ReplicaSet |
| `audit` | Pod is allowed | Annotation `pod-security.kubernetes.io/audit-violations` on the audit event in the API server audit log |
| `warn` | Pod is allowed | `Warning:` line returned to the client (kubectl prints it) |

`audit` and `warn` also evaluate workload objects (Deployment, StatefulSet, Job and so on), so a bad Deployment template warns at `kubectl apply` time. `enforce` only evaluates pods.

`kubectl label --dry-run=server ns ... enforce=restricted`: when the enforce label on a namespace changes, the API server evaluates all existing pods in that namespace against the new level and returns warnings for the ones that would be rejected. With `--dry-run=server` the label is not persisted. This is the safe impact check before a change.

Staging pattern: `enforce=baseline` blocks the dangerous things today (privileged, host namespaces, hostPath). `audit=restricted` and `warn=restricted` collect evidence of the gap to restricted without blocking anyone. When the dry run is clean, raise `enforce`.

Why pin `*-version`: a cluster upgrade can add checks to `restricted`. With `latest` the next upgrade changes what is rejected. Pin, then bump the version label as its own reviewed change.

How to see audit annotations in this lab (the `cks` cluster writes an audit log):

```bash
# Status: not run
docker exec cks-control-plane grep -h 'audit-violations' /var/log/kubernetes/audit/audit.log | tail -1 | jq '.annotations'
```

If the audit policy logs pods at level `None`, you will not see these. Scenario `cks/runtime/03` covers policy levels.

What changed in `legacy-agent`: pod `securityContext` with `runAsNonRoot`, `runAsUser: 10001`, `seccompProfile: RuntimeDefault`; container `allowPrivilegeEscalation: false` and `capabilities.drop: [ALL]`. Same fields as scenario 01.

## Break it and redo

```bash
# Status: not run
./reset.sh && ./setup.sh
# Stopwatch. Do all four steps from memory, including the dry-run label command.
./verify.sh
```

Target: under 5 minutes.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the same rollout you use for a new guardrail across an AWS Organization. `warn` and `audit` equal running an AWS Config rule or a Security Hub control in detective mode across all accounts and reading the findings. `enforce` equals attaching the deny SCP to the OU. The server-side dry run is the Kubernetes version of running the IAM policy simulator, or checking CloudTrail for the denied actions, before you attach the SCP. Staging `baseline` enforce plus `restricted` audit is the same as enforcing the "no public S3" SCP today while running the stricter "KMS CMK required" check as detective until workloads migrate.

## Sources

- Kubernetes docs "Pod Security Standards", "Encrypting Confidential Data at Rest", "Secrets" and multi-tenancy pages (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
