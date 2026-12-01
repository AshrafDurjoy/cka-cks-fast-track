# 01. Rolling update with zero downtime, then roll back

Lab: kind-cka
Status: not run

## Scenario

In `cka-wl-01`, Deployment `web` runs 4 replicas of `nginx:1.27.3`. Make rollouts keep all 4 pods serving (`maxSurge: 1`, `maxUnavailable: 0`), update to `nginx:1.27.4`, then roll back to the previous revision. The `1.27.4` tag is assumed to exist on Docker Hub (not checked); use any newer 1.27 tag if it does not.

```bash
cka/workloads/01-rollout-rollback/setup.sh
```

## Solution

```bash
kubectl -n cka-wl-01 patch deploy web -p '{"spec":{"strategy":{"rollingUpdate":{"maxSurge":1,"maxUnavailable":0}}}}'
kubectl -n cka-wl-01 set image deploy/web nginx=nginx:1.27.4
kubectl -n cka-wl-01 rollout status deploy/web
kubectl -n cka-wl-01 rollout history deploy/web
kubectl -n cka-wl-01 rollout undo deploy/web                 # or --to-revision=1
kubectl -n cka-wl-01 rollout status deploy/web
kubectl -n cka-wl-01 get deploy web -o jsonpath='{..image}'  # nginx:1.27.3
```

## Explanation

| Field or command | What it does | How to check |
| --- | --- | --- |
| `strategy.type: RollingUpdate` | Default. Replaces pods a few at a time. `Recreate` kills all first | `get deploy -o yaml` |
| `maxSurge: 1` | At most 1 pod above `replicas` during the rollout | Watch `get pods` during the update |
| `maxUnavailable: 0` | Never fewer ready pods than `replicas`. Needs a readiness probe to mean anything | Old pods only go once new ones are Ready |
| `set image deploy/web nginx=...` | `nginx` is the container name. Changes the pod template, which makes a new ReplicaSet | `get rs` |
| `rollout history` | Lists revisions. Add a `kubernetes.io/change-cause` annotation to see why each happened | `rollout history --revision=2` |
| `rollout undo` | Copies the previous ReplicaSet's template back. That becomes a new revision number | revision annotation goes up |
| `revisionHistoryLimit` (default 10) | How many old ReplicaSets are kept for undo | `get rs` |

`rollout pause` and `rollout resume` let you batch several template changes into one rollout.

## Break it and redo

```bash
cka/workloads/01-rollout-rollback/reset.sh
cka/workloads/01-rollout-rollback/setup.sh
cka/workloads/01-rollout-rollback/verify.sh   # after your attempt
```

Variant: do it all declaratively. Export the YAML with `get deploy web -o yaml`, edit strategy and image, `kubectl apply`, then `rollout undo --to-revision=1`.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same choices as a pipeline-driven Auto Scaling group instance refresh: minimum healthy percentage 100 with extra capacity during the change, and a fast rollback path to the last known good launch template. Write the rollback step in the deployment plan before you need it.

## Sources

- Kubernetes docs pages on Deployments, probes, resource management, HPA, ConfigMaps and Secrets, affinity (kubernetes.io, allowed in the exam): not opened this cycle, not checked.
