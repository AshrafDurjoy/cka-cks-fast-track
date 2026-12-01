# 01. Seccomp RuntimeDefault and dropped capabilities

Lab: kind-cks
Status: not run

## Scenario

In `cks-sh-01`, Deployment `worker` only prints the date, yet it runs privileged with no seccomp profile. Run it under the container runtime's default seccomp profile, with privilege escalation off and every Linux capability dropped, and prove the filter is active inside the container.

```bash
cks/system-hardening/01-seccomp-capabilities/setup.sh
```

## Solution

```bash
kubectl --context kind-cks -n cks-sh-01 edit deploy worker
```

Replace the container's `securityContext` with:

```yaml
securityContext:
  privileged: false
  allowPrivilegeEscalation: false
  runAsNonRoot: true
  runAsUser: 65534
  capabilities:
    drop: ["ALL"]
  seccompProfile:
    type: RuntimeDefault
```

```bash
kubectl --context kind-cks -n cks-sh-01 exec deploy/worker -- grep Seccomp /proc/1/status   # Seccomp: 2
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `privileged: true` | Near-full host access: all devices, all capabilities | `get deploy -o yaml` |
| `seccompProfile: RuntimeDefault` | A system-call allow list from the runtime (containerd); blocks rarely needed, risky calls | `/proc/1/status` Seccomp 2 means filter |
| `Localhost` profile | Your own JSON profile from the node's seccomp directory (kubeadm lab, CKS topic) | `localhostProfile` path |
| `capabilities.drop: [ALL]` | Removes root's special powers (net admin, sys admin, and the rest) | `grep Cap /proc/1/status` |
| `allowPrivilegeEscalation: false` | Blocks setuid tricks that gain more privilege than the parent | Pod Security `restricted` requires it |
| `runAsNonRoot`, `runAsUser` | Not root inside the container | `id` in the container |

AppArmor is the other host-level control on the exam; it needs the kubeadm lab, where the profile is loaded on the node (`apparmor_parser`) and referenced from the pod (field names differ by Kubernetes version, not checked).

## Break it and redo

```bash
cks/system-hardening/01-seccomp-capabilities/reset.sh
cks/system-hardening/01-seccomp-capabilities/setup.sh
cks/system-hardening/01-seccomp-capabilities/verify.sh
```

Variant: on the kubeadm lab, write a `Localhost` seccomp profile that denies `mkdir`, reference it, and show `mkdir /tmp/x` fails inside the pod.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

The workload version of a hardened AMI baseline: least privilege on the host, defaults that block what nobody needs, and a check you can show an auditor. A Pod Security `restricted` namespace enforces most of this automatically (`security/pod-security`).

## Sources

- Kubernetes docs "Restrict a Container's Syscalls with seccomp" and "Configure a Security Context for a Pod or Container": not opened this cycle, not checked.
