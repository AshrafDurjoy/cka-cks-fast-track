# 05. ConfigMap as env, Secret as a file

Lab: kind-cka
Status: not run

## Scenario

In `cka-wl-05`, create ConfigMap `app-config` (`mode=prod`), Secret `db-creds` (`password=changeme-demo`, a demo value) and pod `app` (busybox) that reads `APP_MODE` from the ConfigMap and gets the password as a read-only file at `/etc/app/creds/password`. The password must not be in any environment variable.

```bash
cka/workloads/05-configmap-secret/setup.sh
```

## Solution

```bash
kubectl -n cka-wl-05 create configmap app-config --from-literal=mode=prod
kubectl -n cka-wl-05 create secret generic db-creds --from-literal=password=changeme-demo
kubectl -n cka-wl-05 run app --image=busybox:1.36.1 --dry-run=client -o yaml -- sleep infinity > app.yaml
# add env.valueFrom.configMapKeyRef, a secret volume and a volumeMount (see solution.sh)
kubectl -n cka-wl-05 apply -f app.yaml
kubectl -n cka-wl-05 exec app -- printenv APP_MODE              # prod
kubectl -n cka-wl-05 exec app -- cat /etc/app/creds/password    # changeme-demo
```

## Explanation

| Field | What it does | How to check |
| --- | --- | --- |
| `env[].valueFrom.configMapKeyRef` | One key into one env var. Read once at container start; changes need a restart | `printenv` |
| `envFrom.configMapRef` | Every key as an env var | `printenv` |
| `volumes[].secret.secretName` | Every key becomes a file. Mounted files update when the Secret changes (not with `subPath`) | `ls /etc/app/creds` |
| `readOnly: true` | The app cannot write to the mount | `touch` fails |
| Secret `data` | Base64, not encryption. Anyone who can `get secret` can read it | `get secret -o jsonpath='{.data.password}' | base64 -d` |

Why a file rather than an env var: env vars leak into crash dumps, child processes and `describe` output from careless tooling. Files can be rotated in place. Encryption at rest and RBAC on Secrets are CKS topics (`cks/microservice-vulns/03`, `04`).

## Break it and redo

```bash
cka/workloads/05-configmap-secret/reset.sh
cka/workloads/05-configmap-secret/setup.sh
cka/workloads/05-configmap-secret/verify.sh   # after your attempt
```

Variant: change `mode` to `staging` in the ConfigMap and see that `APP_MODE` does not change until the pod is recreated, while a mounted ConfigMap file would.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same split as SSM Parameter Store for config and Secrets Manager for credentials, read at runtime rather than baked into the image or the user data. On EKS the production pattern is the Secrets Store CSI driver or External Secrets pulling from Secrets Manager through IRSA, so the secret never lives in Git.

## Sources

- Kubernetes docs pages on Deployments, probes, resource management, HPA, ConfigMaps and Secrets, affinity (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
