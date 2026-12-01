# 05. Build a multi-tenant namespace: quota, limits, default deny, RBAC

Lab: kind-cks
Status: not run

## Scenario

Tenant `team-a` gets namespace `cks-mv-05`. It already runs a web server (`web`, port 8080) and a client pod (`tenant-client`). Another tenant's pod (`intruder`) runs in `cks-mv-05-other` and can currently reach `web`.

Your task, in `cks-mv-05`:

1. LimitRange `tenant-limits`: default container request `100m` CPU / `64Mi`, default limit `250m` / `128Mi`.
2. ResourceQuota `tenant-quota`: max 10 pods, `requests.cpu: 2`, `requests.memory: 2Gi`, `limits.cpu: 4`, `limits.memory: 4Gi`.
3. NetworkPolicies: default deny all ingress and egress, then allow traffic inside the namespace and DNS to kube-dns.
4. RBAC: group `team-a` can manage Deployments, Pods, Services and ConfigMaps in this namespace only, and cannot change NetworkPolicies, quotas or limits.

## Solution

```bash
# Status: not run
./solution.sh            # applies the manifests below
```

```yaml
# LimitRange: defaults for containers that do not set resources
apiVersion: v1
kind: LimitRange
metadata: {name: tenant-limits, namespace: cks-mv-05}
spec:
  limits:
  - type: Container
    defaultRequest: {cpu: 100m, memory: 64Mi}
    default: {cpu: 250m, memory: 128Mi}
    max: {cpu: "1", memory: 1Gi}
---
apiVersion: v1
kind: ResourceQuota
metadata: {name: tenant-quota, namespace: cks-mv-05}
spec:
  hard: {pods: "10", requests.cpu: "2", requests.memory: 2Gi, limits.cpu: "4", limits.memory: 4Gi}
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata: {name: default-deny-all, namespace: cks-mv-05}
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
# plus allow-same-namespace and allow-dns-egress, see solution.sh
```

Role `tenant-developer` and RoleBinding to `Group team-a` are in `solution.sh`.

## Explanation

LimitRange (`type: Container`):

| Field | Meaning |
| --- | --- |
| `defaultRequest` | Request injected into a container that sets none. Scheduler uses requests to place pods. |
| `default` | Limit injected into a container that sets none. Limits cap CPU (throttle) and memory (OOM kill). |
| `max` | Reject any container asking for more than this. |

It is enforced by the `LimitRanger` admission plugin at pod creation. Existing pods are not changed.

ResourceQuota `spec.hard`: totals across the namespace. `pods: "10"` caps object count. `requests.cpu` and friends cap the sum of all pod requests. Once a quota covers `requests.cpu`, every new pod must declare a CPU request or it is rejected. That is why LimitRange must exist first: it fills in the defaults. Check usage with `kubectl describe quota -n cks-mv-05`.

NetworkPolicy:

| Policy | podSelector | Effect |
| --- | --- | --- |
| `default-deny-all` | `{}` (all pods) | `policyTypes: [Ingress, Egress]` with no rules: nothing in or out. |
| `allow-same-namespace` | `{}` | `ingress.from.podSelector: {}` and `egress.to.podSelector: {}`. An empty podSelector inside `from`/`to` means "pods in this namespace". |
| `allow-dns-egress` | `{}` | Egress to pods `k8s-app=kube-dns` in namespace `kubernetes.io/metadata.name=kube-system`, UDP and TCP 53. Without this, name lookups fail and it looks like the app is broken. |

Policies are additive allow-lists. Once any policy selects a pod for a direction, only traffic allowed by some policy passes. The namespace label `kubernetes.io/metadata.name` is set automatically on every namespace, so it is a safe selector.

NetworkPolicy needs a CNI that enforces it. kindnet enforces NetworkPolicy from kind v0.24 onward. If the cross-namespace test still succeeds after the solution, check your kind version or the CNI the lab uses.

RBAC: the built-in ClusterRole `edit` lets the holder create, delete and modify NetworkPolicies, so a tenant with `edit` can delete its own default deny. The solution uses a custom Role with only `apps/deployments`, `pods`, `pods/log`, `services`, `configmaps`. Quotas and LimitRanges are not in the list, so the tenant cannot raise their own limits.

How to check:

```bash
# Status: not run
kubectl --context kind-cks -n cks-mv-05 auth can-i delete networkpolicies --as=alice --as-group=team-a   # no
kubectl --context kind-cks -n cks-mv-05 auth can-i create deployments --as=alice --as-group=team-a       # yes
kubectl --context kind-cks -n cks-mv-05-other exec intruder -- wget -qO- -T 3 http://web.cks-mv-05:8080   # times out
kubectl --context kind-cks -n cks-mv-05 exec tenant-client -- wget -qO- -T 3 http://web:8080              # works
```

## Break it and redo

```bash
# Status: not run
./reset.sh && ./setup.sh
# Stopwatch. Write all four objects from memory. Common mistake: forgetting DNS egress.
./verify.sh
```

Target: under 8 minutes.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

A namespace per tenant is the Kubernetes version of an account per workload from account vending. The pieces map directly: ResourceQuota is service quotas and AWS Budgets per account; LimitRange is the default instance sizes baked into the vending baseline; default-deny NetworkPolicy is a VPC with no routes except those you add, or a Transit Gateway route table that isolates spoke VPCs and allows only shared services (DNS here plays the part of the Route 53 Resolver endpoints in the shared services VPC); the custom Role that cannot edit NetworkPolicy is the permission boundary or SCP that stops the account admin from deleting the guardrails the platform team installed. In Terraform, all four objects belong in the tenant vending module, created with the namespace, never by the tenant.

## Sources

- Kubernetes docs "Pod Security Standards", "Encrypting Confidential Data at Rest", "Secrets" and multi-tenancy pages (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
