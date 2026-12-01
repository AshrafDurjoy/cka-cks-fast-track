# Acceptance and test map: B79 Argo CD hooks and self-heal

Status: every level except the optional server dry run was run on the build laptop, because this lesson is a lint-and-fix exercise on YAML files. Argo CD itself was not started, so nothing here proves how Argo CD behaves. Facts about hook behaviour come from search snippets.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Hooks, delete policy, phases, migration Jobs, self-heal, waves, PostSync, skipped folders, report, perf (21) | `python3 gitops/argocd-hooks/tests/test_argo_check.py` | Build laptop | Pass |
| Integration | Broken tree shows six kinds, fixed tree clean, this repo's own gitops tree clean, bad arguments refused | `gitops/argocd-hooks/tests/integration.sh` | Build laptop | Pass |
| Functional | setup, verify fails, two lazy fixes refused, real fix passes | `gitops/argocd-hooks/tests/functional.sh` | Build laptop | Pass |
| End to end | Integration, functional, then a server dry run of the fixed manifests when a cluster is reachable | `gitops/argocd-hooks/tests/e2e.sh` | Build laptop (dry run not run) | Partly run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 6,300 files checked in under 10 s (measured 5.4 s here, mostly file opens) | `test_argo_check.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | an app with auto-sync, selfHeal and a migration hook | you run the checker | it warns that a heal is not a sync, so the hook is skipped | `python3 gitops/argocd-hooks/argo_check.py gitops/argocd-hooks/fake/broken` |
| 2 | a schema migration written as a plain Job | you run the checker | it asks for a PreSync hook so the migration runs before the Deployment | same |
| 3 | a Deployment in an earlier wave than its Namespace | you run the checker | it reports the wave order | same |
| 4 | you delete the migration to make the checker quiet | you run `verify.sh` | it fails: the migration must stay as a PreSync hook | `tests/functional.sh` |
| 5 | an interviewer asks "a migration did not run after a deploy, why?" | you answer in 3 minutes | self-heal heals drift and runs no hooks (a sync window or a manual change can make a sync only a heal); make migrations hooks and check what kind of operation ran | spoken |
| 6 | an interviewer asks "a PostSync smoke test failed, did Argo roll back?" | you answer in 2 minutes | no: the sync is marked Failed and the resources stay; add a SyncFail hook, an alert and a rollback runbook | spoken |

Not checked: the annotation names, the hook phase list (including PostDelete), default ordering of Namespaces and CRDs, and what a hook with no delete policy does. The Argo CD docs page opened returned only its menu.
