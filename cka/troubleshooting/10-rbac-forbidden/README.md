# 10. RBAC: service account is forbidden

Lab: kind-cka
Status: not run

## Scenario

The app in `cka-ts-10` runs as service account `app` and gets `Forbidden` when it lists pods. Give it get, list and watch on pods in its own namespace and nothing more. Do not grant cluster-wide access.

```bash
cka/troubleshooting/10-rbac-forbidden/setup.sh
```

## Solution

```bash
kubectl auth can-i list pods -n cka-ts-10 --as=system:serviceaccount:cka-ts-10:app   # no
kubectl -n cka-ts-10 create role pod-reader --verb=get,list,watch --resource=pods
kubectl -n cka-ts-10 create rolebinding app-pod-reader --role=pod-reader --serviceaccount=cka-ts-10:app
kubectl auth can-i list pods -n cka-ts-10 --as=system:serviceaccount:cka-ts-10:app   # yes
kubectl auth can-i delete pods -n cka-ts-10 --as=system:serviceaccount:cka-ts-10:app # no
```

## Explanation

| Object or flag | What it does | How to check |
| --- | --- | --- |
| Role | Allowed verbs on resources, inside one namespace. Additive only, there is no deny | `kubectl -n cka-ts-10 describe role pod-reader` |
| RoleBinding | Gives a Role (or a ClusterRole) to subjects, inside the binding's namespace | `kubectl -n cka-ts-10 describe rolebinding` |
| ClusterRole plus ClusterRoleBinding | Same, for every namespace and for cluster-scoped resources. Too wide here | `kubectl get clusterrolebinding -o wide` |
| `--serviceaccount=<ns>:<name>` | Subject is a service account | Binding YAML `subjects[].kind: ServiceAccount` |
| `--as=system:serviceaccount:<ns>:<name>` | Impersonate the account to test | `kubectl auth can-i ... --as=...` |
| `kubectl auth can-i --list --as=...` | Everything the subject can do | Read it before and after |

A RoleBinding can point at a ClusterRole (for example the built-in `view`). The permissions then apply only in the binding's namespace. That is the usual way to reuse a role safely.

## Break it and redo

```bash
cka/troubleshooting/10-rbac-forbidden/reset.sh
cka/troubleshooting/10-rbac-forbidden/setup.sh
cka/troubleshooting/10-rbac-forbidden/verify.sh   # after your fix
```

Variant: write the Role and RoleBinding as YAML from `--dry-run=client -o yaml`, then reuse the built-in `view` ClusterRole through a RoleBinding instead and compare what `can-i --list` shows.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same least-privilege thinking as an IAM role in a member account: allow the action, scope it to the resource, then prove the deny. `kubectl auth can-i` plays the part of the IAM policy simulator. RoleBinding to a ClusterRole is like attaching a managed policy but scoping it with a permissions boundary.

## Sources

- Kubernetes docs task pages "Debug Pods", "Debug Services", "Troubleshooting Clusters" (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
