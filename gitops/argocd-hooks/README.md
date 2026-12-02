# Argo CD hooks, sync waves and self-heal (B79)

Status: unit, integration and functional tested on YAML trees; never run against Argo CD. Free, no cluster needed. Facts marked "not checked" were not confirmed against the Argo CD docs (the page opened returned only its menu).

An Argo CD sync can run hooks around the normal apply: PreSync before it, PostSync after it, SyncFail when it fails. Sync waves order resources inside a phase. Auto-sync with selfHeal also re-applies a resource that someone changed by hand, and a CNCF blog post from 20 November 2026 (search snippet, page not opened) reports that healing drift runs no hooks. So a migration that only lives in a hook can be skipped.

## Files

| File | What it does |
| --- | --- |
| `argo_check.py` | Lints a GitOps tree: unknown hook phase, non-integer wave, hook without a delete policy, migration Job that is not a hook, selfHeal on an app with hooks, workload before its Namespace or CRD, PostSync without SyncFail. |
| `fake/broken`, `fake/fixed` | A small app (Application plus manifests) with six planted faults, and the fixed version. |
| `setup.sh`, `verify.sh`, `solution.sh`, `reset.sh` | The lesson: copy the broken tree into `lab/`, fix it, check it. |
| `tests/`, `acceptance.md` | The six test levels. |

## The lesson

```bash
gitops/argocd-hooks/setup.sh
python3 gitops/argocd-hooks/argo_check.py gitops/argocd-hooks/lab      # read the problems
# edit the files in gitops/argocd-hooks/lab, then:
gitops/argocd-hooks/verify.sh
```

Rules: keep the Deployment, keep the migration as a PreSync hook, keep auto-sync on the Application. `verify.sh` refuses fixes that delete the problem. `solution.sh` replaces `lab/` with the fixed tree.

## What each fix means

| Problem | Why it matters | Fix |
| --- | --- | --- |
| selfHeal with hooks | a heal is not a sync, so hooks do not run on it | turn selfHeal off for this app, or make sure the hook work is safe to miss |
| migration is a plain Job | nothing orders it before the Deployment | PreSync hook with a delete policy |
| Namespace in a later wave than the Deployment | the Deployment is applied first | give the Namespace a lower wave |
| hook without a delete policy | leftovers of the last run are not handled on purpose | set `hook-delete-policy` (BeforeHookCreation is the usual choice, not checked) |
| hook phase `PreDeploy` | not a phase, so it never runs as intended | `SyncFail` for a failure notice |
| PostSync with no SyncFail | a failed PostSync does not roll back (snippet) | add a SyncFail hook and a rollback runbook |

## Limits

- It reads YAML only. It cannot tell what Argo CD would do, such as whether a given sync is a heal or a deploy.
- Helm hooks and Kustomize generators are not expanded.
- Folders named `fake`, `lab`, `.git` and `node_modules` are skipped when scanning, so the planted faults do not count against this repo.
