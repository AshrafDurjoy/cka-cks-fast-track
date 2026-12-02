# First merged pull request to a Kubernetes or GPU project (roadmap M32)

Status: template. Project rules (CLA, DCO, labels, test commands) are from memory and not checked; read each project's CONTRIBUTING.md before starting.

## Why

A merged PR in a project the target employers run is public proof that you can read a large codebase, follow review, and ship. Labs list Kubernetes internals and Kueue or KubeRay style work (`docs/employers.md`).

## Where to look

| Project | Search | Fits the repo lessons |
| --- | --- | --- |
| kubernetes/website | `is:issue is:open label:"good first issue"` | Docs fixes from what you learned in `cka/` |
| kubernetes-sigs/kueue | `label:"good first issue"` or `label:"help wanted"` | `gpu/kueue` |
| ray-project/kuberay | `label:"good first issue"` | `ai-infra/ray` |
| NVIDIA/dcgm-exporter | open issues, docs gaps | `gpu/cost` |
| kubernetes-sigs/kind | `label:"good first issue"` | Every lab |
| kubernetes/kubernetes | `label:"good first issue" label:"sig/cli"` (kubectl) | `tools/go/kgpu` |

Start with docs or tests in a project you have run. Code PRs come second.

## Steps

1. Read CONTRIBUTING.md; sign the CLA (CNCF projects use the EasyCLA bot) or add `Signed-off-by` for DCO (`git commit -s`).
2. Comment on the issue: what you plan to change, and ask to be assigned. Wait for a yes.
3. Fork, branch, build, and run the project's own tests before changing anything (`make test` or the documented command).
4. Make the smallest change that fixes the issue. Add or update a test.
5. Open the PR with the template filled, link the issue, and say how you tested it.
6. Answer review the same day if you can. Squash or fix up commits as the maintainers ask.
7. After merge, add it to the CV and `portfolio/04-tools`.

## Tracking

| Date | Project | Issue | PR | Status | What I learned |
| --- | --- | --- | --- | --- | --- |

Use your personal GitHub identity only (`AshrafDurjoy`), never the work account.
