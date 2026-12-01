# 01. Over-privileged service account

Lab: kind-cks
Status: not run

## Scenario

In `cks-ch-01`, Deployment `app` runs as service account `app`, which someone bound to `cluster-admin`. The app never calls the Kubernetes API. Remove the excess power and make sure its pods get no API token at all.

```bash
cks/cluster-hardening/01-sa-overprivileged/setup.sh
```

## Solution

```bash
kubectl --context kind-cks get clusterrolebindings -o wide | grep cks-ch-01
kubectl --context kind-cks auth can-i '*' '*' --as=system:serviceaccount:cks-ch-01:app      # yes (bad)
kubectl --context kind-cks delete clusterrolebinding cks-ch-01-app-admin
kubectl --context kind-cks -n cks-ch-01 patch sa app -p '{"automountServiceAccountToken":false}'
kubectl --context kind-cks -n cks-ch-01 rollout restart deploy/app
kubectl --context kind-cks auth can-i '*' '*' --as=system:serviceaccount:cks-ch-01:app      # no
```

## Explanation

| Item | What it does | How to check |
| --- | --- | --- |
| ClusterRoleBinding to `cluster-admin` | Full control of the whole cluster for anyone holding the token | `get clusterrolebindings -o wide` |
| Mounted token | `/var/run/secrets/kubernetes.io/serviceaccount/token` lets any process in the pod call the API | `exec ... ls` that path |
| `automountServiceAccountToken: false` | On the service account (all pods) or the pod spec (one pod). Pod spec wins | `get sa -o yaml` |
| Restart needed | Mounts are set when the pod starts | `rollout restart` |
| `auth can-i --list --as=...` | Everything a subject can do; the quickest RBAC audit | run it before and after |

Finding these in a real cluster: list every ClusterRoleBinding to `cluster-admin`, and every RoleBinding that grants `*` verbs or `secrets` access.

## Break it and redo

```bash
cks/cluster-hardening/01-sa-overprivileged/reset.sh
cks/cluster-hardening/01-sa-overprivileged/setup.sh
cks/cluster-hardening/01-sa-overprivileged/verify.sh
```

Variant: the app does need to read ConfigMaps in its own namespace. Give it exactly that with a Role and RoleBinding, keep automount off for every other pod, and turn it on only in that pod's spec.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

The cluster version of finding an EC2 instance profile with AdministratorAccess. Same audit (who has `*`), same fix (least privilege, scoped to what the workload calls), same prevention (a policy that refuses new admin bindings, like an SCP or permission boundary).

## Sources

- Kubernetes docs "Using RBAC Authorization" and "Configure Service Accounts for Pods": not opened this cycle, not checked.
