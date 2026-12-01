# 01. GitOps: sync, break by commit, roll back by commit

Lab: kind-cka with Argo CD installed (`gitops/argocd/install.sh`)
Status: not run

## Scenario

Plan day 18. Argo CD deploys `gitops/workloads/demo-web` from this repo. Ship a bad release through Git (an image tag that does not exist), watch Argo CD report it, then roll back the right way. The check (`verify.sh`) passes when the app is Synced, Healthy and the live image equals what Git says.

## Solution

```bash
gitops/argocd/install.sh
# private repo: add a read-only deploy key (README step 3), then
kubectl --context kind-cka apply -f gitops/argocd/root-app.yaml
kubectl --context kind-cka -n argocd get applications             # root, demo-web: Synced, Healthy

# bad release
sed -i '' 's#nginx:1.27.3#nginx:1.27.99-doesnotexist#' gitops/workloads/demo-web/deployment.yaml
git commit -am "demo-web: bad release" && git push origin HEAD:refs/heads/main   # from the personal network
kubectl -n argocd get application demo-web -w                       # Synced, Degraded or Progressing
kubectl -n demo-web get pods                                       # ImagePullBackOff on the new pod

# roll back through Git
git revert --no-edit HEAD && git push origin HEAD:refs/heads/main
gitops/01-sync-and-rollback/verify.sh                                # PASS
```

## Explanation

| Part | What it does | How to check |
| --- | --- | --- |
| Application | Says "make namespace X look like path Y at revision Z" | `kubectl -n argocd get application -o yaml` |
| App of apps (`root`) | An Application whose path holds more Applications, so adding a file adds an app | `get applications` |
| `automated.prune` | Deletes resources removed from Git | Remove `service.yaml`, watch it go |
| `automated.selfHeal` | Undoes manual `kubectl` changes | `kubectl scale` and watch it snap back |
| Sync status | Does the cluster match Git? | `Synced` or `OutOfSync` |
| Health status | Are the objects working? A synced bad release is `Synced` and `Degraded` | `Healthy`, `Progressing`, `Degraded` |
| `git revert` | The GitOps rollback: Git stays the source of truth | `git log` |
| `argocd app rollback` | Emergency only: it fights automated sync, and Git no longer describes the cluster | `verify.sh` fails on the drift |

The interview line: in GitOps the rollback is a commit, not a command, and the audit trail is the Git history.

## Break it and redo

```bash
kubectl -n demo-web scale deploy web --replicas=5     # watch self-heal put it back to 2
gitops/01-sync-and-rollback/verify.sh
```

Variant: add a second app (`gitops/apps/` plus `gitops/workloads/<name>/`) from a blank file and get it Synced without touching `kubectl apply`.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the same control as landing-zone changes through pull requests and a pipeline: no console changes, every change reviewed, drift detected and reverted. Argo CD's self-heal is the cluster version of AWS Config remediation, and `git revert` is the rollback plan the change ticket asks for.

## Sources

- `argoproj/argocd-example-apps` and the Argo CD docs on cluster bootstrapping (app of apps), per `docs/enterprise-patterns.md`: not opened this cycle, not checked.
