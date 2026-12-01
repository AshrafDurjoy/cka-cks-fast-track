# Design 08: CI/CD for 500 services

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- 500 services, 100 engineering teams, 2,000 merges a day, deploys to 3 environments across 20 clusters.
- Every deploy traceable to a commit, approved for production, and reversible within 5 minutes.
- Regulated: separation of duties, signed images, audit trail.

## Numbers

| Item | Working |
| --- | --- |
| Builds per day | 2,000 merges plus PR builds, say 6,000 |
| Build minutes | 6,000 x 10 min = 60,000 runner minutes a day, about 42 runners busy all day |
| Peak | 3x average in working hours, so about 130 runners, autoscaled |
| Artifacts | 2,000 images a day x 200 MB = 400 GB a day before deduplication |

## Design

- CI: GitHub Actions with autoscaled self-hosted runners (Actions Runner Controller on Kubernetes), shared reusable workflows owned by the platform team.
- Supply chain: build once, scan (Trivy), sign (cosign), push by digest; environments promote the same digest.
- CD: GitOps with Argo CD; one app-of-apps per cluster; promotion is a PR that bumps the digest in an environment overlay.
- Progressive delivery: Argo Rollouts canary with metric analysis (`observability/rollouts`).
- Auth: OIDC from CI to cloud (`gitops/github-oidc`), no long-lived keys.
- Policy: admission control rejects unsigned images and floating tags.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Shared workflow bug | 500 pipelines break at once | Version shared workflows, roll out to a canary group of repos |
| Runner pool exhausted | Queue grows | Autoscale on queue depth, cap per team |
| Bad deploy | Outage | Canary analysis auto-aborts; revert the PR for instant rollback |
| Argo CD down | No deploys | Clusters keep running; deploys wait; HA Argo CD |

## Trade-offs

Central pipelines (consistent, a bottleneck team) versus team-owned (flexible, drift); GitOps pull (audit, drift repair) versus push (simpler, credentials everywhere); speed versus approvals.

## Spoken-review checklist

- [ ] Computed runner capacity
- [ ] Explained build once, promote by digest
- [ ] Covered rollback in minutes
- [ ] Named the audit and signing controls

## Sources

- Argo CD and Argo Rollouts docs, GitHub Actions docs (reusable workflows, OIDC), Sigstore cosign docs: not opened this cycle, not checked.
