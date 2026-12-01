# 04. Mount Secrets as files and limit who can read them

Lab: kind-cks
Status: not run

## Scenario

Namespace `cks-mv-04` runs Deployment `app` with ServiceAccount `app`. The API key from Secret `api-key` is injected as the environment variable `API_KEY`. The ServiceAccount is bound to a Role that allows every verb on every Secret in the namespace. A second Secret, `payroll-db`, lives in the same namespace and the app has no business reading it.

Your task:

1. Remove the env var. Mount `api-key` as a read-only file at `/etc/app/api-key` (file mode `0440`, group `10001` via `fsGroup`).
2. Replace the Role so the ServiceAccount can only `get` the Secret named `api-key`. No `list`, no `watch`, no other Secrets.

## Solution

```bash
# Status: not run
K="kubectl --context kind-cks -n cks-mv-04"

# Role: one verb, one named object
$K create role app-secret-reader --verb=get --resource=secrets --resource-name=api-key \
  --dry-run=client -o yaml | $K apply -f -
$K delete role app-secrets-admin --ignore-not-found
$K create rolebinding app-secret-reader --role=app-secret-reader --serviceaccount=cks-mv-04:app \
  --dry-run=client -o yaml | $K apply -f -
$K delete rolebinding app-secrets-admin --ignore-not-found

# Deployment: volume instead of env (full manifest in solution.sh)
#   volumes:      - name: api-key, secret: {secretName: api-key, defaultMode: 0440, items: [{key: key, path: api-key}]}
#   volumeMounts: - name: api-key, mountPath: /etc/app, readOnly: true

$K auth can-i list secrets --as=system:serviceaccount:cks-mv-04:app        # no
$K auth can-i get secret/api-key --as=system:serviceaccount:cks-mv-04:app  # yes
$K auth can-i get secret/payroll-db --as=system:serviceaccount:cks-mv-04:app  # no
```

## Explanation

Why env vars are worse than files:

| Risk | Env var | Mounted file |
| --- | --- | --- |
| Visible in `kubectl describe pod`? | Name only, but `kubectl exec ... env` and `/proc/<pid>/environ` show the value | Only by reading the file |
| Inherited by child processes | Yes, every subprocess gets it | No |
| Ends up in crash dumps and debug logs | Often (frameworks print the environment) | Rarely |
| Updated when the Secret changes | No, needs a pod restart | Yes, the kubelet refreshes it (not with `subPath`) |

Volume fields:

| Field | Meaning |
| --- | --- |
| `secret.secretName` | The Secret in the same namespace. |
| `items: [{key: key, path: api-key}]` | Project only this key, as file name `api-key`. Without `items` every key becomes a file. |
| `defaultMode: 0440` | Octal file mode: owner and group read. In JSON you would write `288`. |
| `volumeMounts.readOnly: true` | Mount read-only. Secret volumes are tmpfs and read-only already, this makes the intent explicit. |
| `mountPath: /etc/app` | Directory. The file is `/etc/app/api-key`. Do not mount over a directory the app needs. |

Since the container runs as UID 10001 and Secret files are owned by root, mode `0400` would lock the app out. Kubernetes sets the group of the files from `fsGroup`, so the solution sets `fsGroup: 10001` and `defaultMode: 0440` (owner and group read, nothing for others). Read the file with `kubectl exec` to confirm. If you see permission denied, the mode and fsGroup do not match.

RBAC fields:

| Field | Meaning |
| --- | --- |
| `verbs: ["get"]` | Read one object by name. `list` returns every Secret with its data, so `list` is as powerful as `get` on all of them. `watch` streams them. |
| `resourceNames: ["api-key"]` | Limits the rule to one object. Works for `get`, `update`, `patch`, `delete`. It cannot limit `list`, `watch` or `create`, because those requests do not name an object. |
| RoleBinding subject `kind: ServiceAccount` | Grants the Role to the pod identity. Namespace scoped, so no access outside `cks-mv-04`. |

`kubectl auth can-i <verb> <resource>[/<name>] --as=system:serviceaccount:<ns>:<sa>` asks the API server to evaluate RBAC as that identity. It is the fastest proof in the exam.

Other Secret hygiene the exam expects you to know: `automountServiceAccountToken: false` when the pod does not call the API (here it is left on because the app reads its own Secret through the API in this story); anyone who can create pods in a namespace can mount any Secret in it, so `create pods` is effectively read access to all Secrets in that namespace.

## Break it and redo

```bash
# Status: not run
./reset.sh && ./setup.sh
# Stopwatch. Use kubectl create role with --resource-name, edit the deployment with kubectl edit.
./verify.sh
```

Target: under 5 minutes.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is least privilege on Secrets Manager. A Lambda or ECS task role should have `secretsmanager:GetSecretValue` on one secret ARN, not `secretsmanager:*` on `*`, and `ListSecrets` should be denied where it is not needed. `resourceNames` is the Kubernetes version of a resource ARN in an IAM policy, and the fact that `list` cannot be scoped by name matches IAM actions that do not support resource-level permissions. Env vs file maps to ECS task definitions: `secrets` with `valueFrom` injects into env, which shows up in `docker inspect`; a sidecar or the Secrets Manager agent writing to a tmpfs file is the stronger pattern. In a regulated landing zone you also deny `secretsmanager:GetSecretValue` outside the VPC endpoint with an SCP or resource policy, which maps to the NetworkPolicy work in scenario 05.

## Sources

- Kubernetes docs "Pod Security Standards", "Encrypting Confidential Data at Rest", "Secrets" and multi-tenancy pages (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
