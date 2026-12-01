# 06. Helm: install, upgrade, roll back

Lab: kind-cka
Status: not run

## Scenario

"Use Helm and Kustomize to install cluster components" is in the CKA curriculum (verified 2026-12-01). With the local chart in `chart/`, install release `web` in `cka-ca-06` using `values-prod.yaml`, upgrade it to image tag `1.27.4` while keeping those values, then roll back to revision 1. The chart is local, so no repository or network is needed. The `1.27.4` tag is assumed to exist (not checked).

```bash
cka/cluster-admin/06-helm-install/setup.sh
```

## Solution

```bash
cd cka/cluster-admin/06-helm-install
helm template web ./chart -f values-prod.yaml | less                  # see what will be applied
helm -n cka-ca-06 install web ./chart -f values-prod.yaml
helm -n cka-ca-06 upgrade web ./chart -f values-prod.yaml --set image.tag=1.27.4
helm -n cka-ca-06 history web
helm -n cka-ca-06 rollback web 1
helm -n cka-ca-06 get values web                                      # replicaCount: 3
kubectl -n cka-ca-06 get deploy web -o jsonpath='{..image}'           # nginx:1.27.3
```

## Explanation

| Command or file | What it does | How to check |
| --- | --- | --- |
| `Chart.yaml` | Chart name, chart `version` (the package) and `appVersion` (the app) | `helm show chart ./chart` |
| `values.yaml` | Defaults the templates read as `.Values.x` | `helm show values ./chart` |
| `templates/` | Go templates rendered into manifests | `helm template` |
| `-f file` and `--set k=v` | Override values. Later wins; `--set` beats `-f` | `helm get values web` |
| `helm install` | Creates release revision 1, stored as a Secret in the namespace | `kubectl -n cka-ca-06 get secret -l owner=helm` |
| `helm upgrade` | New revision. Without `-f` again, your earlier overrides are dropped (unless `--reuse-values`) | `helm history` |
| `helm rollback web 1` | Re-applies revision 1 as a new revision | `history` shows "Rollback to 1" |
| `helm list -A` | Every release in every namespace | |

On the exam the chart usually comes from a repo: `helm repo add`, `helm repo update`, `helm search repo`, `helm install <name> <repo>/<chart> --version <x>`. Pin `--version`.

## Break it and redo

```bash
cka/cluster-admin/06-helm-install/reset.sh
cka/cluster-admin/06-helm-install/setup.sh
cka/cluster-admin/06-helm-install/verify.sh   # after your attempt
```

Variant: run the upgrade without `-f values-prod.yaml` and see replicas fall back to 1. Explain why before you fix it.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Helm values files per environment are the same idea as Terraform tfvars per environment: one module, many configurations, and the risk of an upgrade silently dropping a setting. Pin chart versions the way you pin module versions, and review the rendered output (`helm template`) the way you review a `terraform plan`.

## Sources

- Kubernetes docs pages on kubeadm upgrade, etcd operations, certificates, CSR, Helm and Kustomize (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
