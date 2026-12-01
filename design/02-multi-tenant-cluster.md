# Design 02: a multi-tenant Kubernetes platform for 20 teams

Status: not run. 40-minute spoken design (plan day 27). Numbers are invented for practice.

## 0-5 min: requirements

- 20 product teams, about 300 services, two environments (non-production, production), two regions.
- Teams deploy themselves through Git; the platform team is 5 people.
- Regulated: least privilege, audit trail, tested controls, cost per team.
- Question to ask first: do teams need cluster-admin-like powers (CRDs, operators)? If yes, that pushes towards cluster-per-team.

## 5-10 min: the big choice

| Option | Good | Bad |
| --- | --- | --- |
| Namespace per team on shared clusters | Cheap, one place to patch, high utilisation | Weaker isolation, shared blast radius, noisy neighbours |
| Cluster per team | Strong isolation, team freedom | Many clusters to upgrade and secure, low utilisation |
| Hybrid: shared clusters by default, dedicated for special cases | Balance | Two models to run |

Pick hybrid, say why: most teams need namespaces; a few (GPU, regulated data) get their own.

## 10-25 min: design

```text
Git (team repos) -> CI (tests, image scan, sign) -> registry
Git (platform repo: clusters, policies, team onboarding) -> Argo CD (app of apps per cluster)
Identity provider groups -> RBAC RoleBindings per team namespace
Each cluster: admission policies, NetworkPolicy default deny, quotas, observability agents, cost labels
Accounts: one account per environment per region, clusters inside, landing-zone guardrails above
```

| Control | How | Repo lesson |
| --- | --- | --- |
| Onboarding | A team file in the platform repo creates namespace, quota, RoleBindings, Argo CD project | `gitops/` |
| Identity | OIDC groups bound to namespaced roles; no per-user certificates | `cka/cluster-admin/05` |
| Network | Default deny per namespace, allow lists by label | `cka/troubleshooting/13`, `cka/networking/05` |
| Pod security | `restricted` enforced, exceptions by label and review | `security/pod-security` |
| Resources | ResourceQuota and LimitRange per namespace | `cka/workloads/03` |
| Workload identity | IRSA or Pod Identity per service account | `security/irsa` |
| Supply chain | Image scan gate, pinned tags or digests | `security/ci-image-scan` |
| Cost | Required labels (team, cost centre), showback reports | `tools/python/tagaudit.py` |

## 25-33 min: failure modes and operations

| Risk | Answer |
| --- | --- |
| One team's bug takes the cluster | Quotas, PodDisruptionBudgets, priority classes, rate limits on the API server |
| Upgrades with 300 services | Staged by environment, API deprecation scans before, canary clusters |
| Policy blocks a release at 6pm | `warn` and `audit` before `enforce`, documented exception process |
| Lost cluster | Clusters are cattle: rebuilt from Git, data lives outside |

## 33-38 min: trade-offs

- Strict defaults slow teams at first; self-service templates win them back.
- Fewer, larger clusters lower cost but raise blast radius; cap cluster size.

## 38-40 min: first 90 days

1. One production cluster per region with the controls above and two pilot teams.
2. Onboarding as code, then the next 10 teams.
3. Cost showback, then quotas tuned from real usage.

## Sources

- Kubernetes multi-tenancy docs, EKS Best Practices Guide (multi-tenancy and security), Argo CD Projects docs (`docs/enterprise-patterns.md`): not opened this cycle, not checked.
