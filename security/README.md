# Security for Project 1: Pod Security, workload identity, image scanning

Status: not run. Plan day 20. Roadmap M11. Security or IAM is in 6 of the 20 counted ads; governance in 5. Deeper CKS drills live in `cks/` (for example `cks/microservice-vulns/01-psa-enforce-restricted`).


**Free M1 path:** IRSA uses `terraform test` mocks and LocalStack for IAM; see `docs/m1-free-path.md`.

## Scenario

Harden the Project 1 platform in three layers: pods cannot run privileged or as root (Pod Security `restricted`), a workload gets AWS access only through its own service account (IRSA), and CI blocks images with known high or critical vulnerabilities.

## Solution

**1. Pod Security (kind or EKS):**

```bash
kubectl apply -f security/pod-security/namespace.yaml
kubectl apply --dry-run=server -f security/pod-security/pod-bad.yaml      # rejected: privileged
kubectl apply -f security/pod-security/deployment-restricted.yaml
security/pod-security/verify.sh
```

**2. IRSA (EKS sandbox, budget alarm in place):**

```bash
cd security/irsa && terraform init && terraform test       # mock provider, free
terraform apply -var oidc_provider_arn=... -var oidc_provider_url=... -var bucket_arn=...
kubectl -n sec-01 create serviceaccount web-reader
kubectl -n sec-01 annotate serviceaccount web-reader eks.amazonaws.com/role-arn=<role_arn output>
kubectl -n sec-01 run awscli --image=amazon/aws-cli:<pinned> --overrides='{"spec":{"serviceAccountName":"web-reader"}}' -- s3 ls s3://<bucket>
```

The Pod Security `restricted` profile will reject that `kubectl run` pod as written; add the same `securityContext` as `deployment-restricted.yaml`, which is the point of layer 1.

**3. Image scan in CI:** copy `ci-image-scan/image-scan.yml` to `.github/workflows/`, open a pull request, read the Trivy table.

## Explanation

| Control | What it stops | Field or setting |
| --- | --- | --- |
| Pod Security `enforce: restricted` | Privileged pods, root, host namespaces, extra capabilities | Namespace labels; checked at admission |
| `warn` and `audit` labels | Nothing blocked; shows what would break, so you can roll out safely | Same labels, other modes |
| `runAsNonRoot`, `allowPrivilegeEscalation: false`, `capabilities.drop: [ALL]`, `seccompProfile: RuntimeDefault` | The fields `restricted` requires | Pod and container `securityContext` |
| `readOnlyRootFilesystem` | Attackers writing tools into the container. Not required by `restricted`, still good | Needs an emptyDir for `/tmp` |
| `automountServiceAccountToken: false` | Free Kubernetes API tokens in pods that do not need them | Pod spec |
| IRSA trust `sub = system:serviceaccount:<ns>:<sa>` | Every other pod assuming the role | IAM trust policy condition |
| One-bucket read policy | Lateral access to other data | IAM policy with no wildcard resource |
| Trivy `exit-code: 1`, `severity: CRITICAL,HIGH`, `ignore-unfixed` | Shipping images with fixable serious CVEs | CI step; exceptions in `.trivyignore` with owner and review date |

IRSA versus EKS Pod Identity: both give a pod its own IAM role. Pod Identity skips the OIDC trust policy and uses an EKS association instead (newer, not checked for feature parity). Know both for interviews.

## Break it and redo

1. Remove `capabilities.drop` from the Deployment and apply: read the `restricted` rejection message.
2. Change the IRSA trust `sub` to `system:serviceaccount:sec-01:*`, run `terraform test`, and say why the test should catch it (extend it if it does not).
3. Scan `nginx:1.21` (an old tag) and read the findings, then decide which you would accept in `.trivyignore` and why.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

These are the cluster versions of three landing-zone controls you already run: SCP-style preventive guardrails (Pod Security at admission), least-privilege roles scoped by trust policy (IRSA, like cross-account roles with external IDs or source conditions), and a pipeline gate that blocks known-bad artefacts (like a config rule or Inspector finding that fails a deployment). In interviews, say it in that order: prevent, scope, detect.

## Sources

- Kubernetes docs "Pod Security Standards", the EKS Best Practices Guide (security), `aquasecurity/trivy-action` README, per `docs/enterprise-patterns.md`: not opened this cycle, not checked.
