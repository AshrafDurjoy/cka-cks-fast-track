# GitOps and CI/CD

Status: not run. Plan day 18. Roadmap M09. CI/CD is in 9 and GitOps in 3 of the 20 counted ads.

| Path | What |
| --- | --- |
| `github-oidc/` | Terraform: GitHub OIDC provider, a read-only plan role, an apply role trusted only from the `sandbox` environment. `terraform test` with a mock provider |
| `github-actions/terraform-eks-lab.yml` | Workflow template: plan on pull request, apply the reviewed plan on main, OIDC, no stored keys |
| `argocd/` | Pinned Argo CD install script and the root (app of apps) Application |
| `apps/` | Child Applications, one file each |
| `workloads/demo-web/` | Kustomize manifests Argo CD deploys |
| `01-sync-and-rollback/` | Lesson: sync, bad release, rollback by commit |
| `argocd-hooks/` | Lint-and-fix lesson: hooks, sync waves, self-heal skipping hooks (`argo_check.py`, no cluster) |
| `tests/test_gitops.py` | Unit tests for the workflow and manifests (`python3 -m unittest discover -s gitops/tests -t .`, needs PyYAML) |

## Order on day 18 (sandbox account, budget alarm already in place)

1. **Remote state:** add an S3 backend to `terraform/eks-lab` (bucket with versioning and encryption; `use_lockfile = true` for S3-native locking on recent Terraform, not checked). The workflow refuses to run without it.
2. **OIDC roles:** `cd gitops/github-oidc && terraform init && terraform test && terraform apply`. Attach least-privilege policies, never AdministratorAccess outside a throwaway sandbox.
3. **Repo settings:** create the `sandbox` environment with yourself as a required reviewer. The `environment:` line in a workflow does not create the approval gate on its own; the rule lives in Settings. Add repo variables `AWS_PLAN_ROLE_ARN`, `AWS_APPLY_ROLE_ARN`, `AWS_REGION`, `TERRAFORM_VERSION`, `ALERT_EMAIL`.
4. **Enable the workflow:** copy `github-actions/terraform-eks-lab.yml` to `.github/workflows/`. Open a pull request that touches `terraform/eks-lab`; read the plan; merge; approve the apply.
5. **Argo CD:** `gitops/argocd/install.sh`, add a read-only deploy key for this private repo (`argocd repo add git@github.com:AshrafDurjoy/cka-cks-fast-track.git --ssh-private-key-path <key>`; keep the key out of the repo), apply `argocd/root-app.yaml`, run lesson 01.
6. **Destroy** the EKS lab in the evening (`terraform destroy`, or a destroy workflow you write as the variant).

Nothing here runs until you copy the workflow into `.github/workflows/`, so pushing this folder costs nothing.
