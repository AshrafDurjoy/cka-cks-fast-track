# Design 09: secrets management for a platform

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- 500 services on 20 clusters need database passwords, API keys and certificates.
- No secret in git, CI logs or container images; rotation without redeploys; every read audited.
- Out of scope: end-user identity (SSO).

## Numbers

| Item | Working |
| --- | --- |
| Secrets | 500 services x 5 = 2,500 secrets |
| Reads | Pods read at start and on refresh every 10 minutes: 5,000 pods / 600 s, about 8 reads per second |
| Rotation | Database passwords every 30 days: about 80 rotations a day |

## Design

- Source of truth: a cloud secrets manager (AWS Secrets Manager) or Vault, one per region.
- Access by workload identity (IRSA or EKS Pod Identity): a pod's service account maps to an IAM role allowed to read only its own paths.
- Delivery: External Secrets Operator syncs into Kubernetes Secrets, or the Secrets Store CSI driver mounts files; apps reload on file change.
- Encryption at rest for Kubernetes Secrets with a KMS key (`cks/microservice-vulns/03`).
- Rotation: the manager rotates; dual credentials (old and new valid together) so apps switch without downtime.
- Short-lived over static: database IAM auth or dynamic credentials where possible.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Secret manager outage | New pods cannot start | Cached copy in the cluster, regional replica |
| Leaked secret | Breach | Rotate fast (runbook), alert on reads from unknown identities |
| Rotation breaks an app | Outage | Dual credentials, canary rotation, monitor auth errors |
| Over-broad IAM role | Service reads others' secrets | Path per service, policy tests (`terraform test`) |

## Trade-offs

Sync to Kubernetes Secrets (simple, a copy in etcd) versus CSI mount (no copy, more moving parts); Vault (dynamic secrets, run it yourself) versus cloud manager (managed, per-secret cost).

## Spoken-review checklist

- [ ] Workload identity, no static cloud keys
- [ ] Rotation without downtime
- [ ] Audit and least privilege
- [ ] Behaviour when the manager is down

## Free on the M1

External Secrets Operator with a fake provider, or LocalStack Secrets Manager (`docs/m1-free-path.md`, not checked).

## Sources

- External Secrets Operator docs, Secrets Store CSI driver docs, AWS Secrets Manager rotation docs: not opened this cycle, not checked.
