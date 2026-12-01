# GPU quotas and fair sharing with Kueue (Phase 1, roadmap M21)

Lab: any cluster with Kueue installed. Without real GPUs, the queueing still works; admitted pods stay Pending for lack of `nvidia.com/gpu`, which is enough to see admission.
Status: not run


**Free M1 path:** see `docs/m1-free-path.md` (row for this lesson). Do the free path first, then spend only to confirm what it cannot show.

## Scenario

Two teams share 4 GPUs. Without control, one team's jobs take all 4. Put both behind one ClusterQueue with a GPU quota, submit more jobs than fit, and watch Kueue hold the rest until quota frees up.

## Solution

```bash
# install Kueue pinned to a release from its releases page (not checked)
kubectl apply --server-side -f https://github.com/kubernetes-sigs/kueue/releases/download/<version>/manifests.yaml
kubectl apply -f gpu/kueue/flavor.yaml -f gpu/kueue/cluster-queue.yaml -f gpu/kueue/local-queues.yaml
for i in 1 2 3 4 5 6; do
  sed "s/name: train-small/name: train-small-$i/" gpu/kueue/job-team-a.yaml | kubectl apply -f -
done
kubectl get workloads -n team-a             # 4 admitted, 2 pending
kubectl get clusterqueue gpu-shared -o wide
```

## Explanation

| Object | Job |
| --- | --- |
| ResourceFlavor `gpu-node` | Which nodes the quota means (labels, tolerations) |
| ClusterQueue `gpu-shared` | The pool: 4 GPUs, plus CPU and memory, for every namespace in the cohort |
| `cohort: ml` | ClusterQueues in one cohort can borrow unused quota from each other |
| LocalQueue `gpu` per team | What teams point their jobs at, in their own namespace |
| `kueue.x-k8s.io/queue-name` label | Sends the Job to Kueue |
| `suspend: true` | Kueue creates no pods until the job is admitted, so pods never sit Pending holding nothing |
| Preemption `LowerPriority` | A higher-priority job can push out a lower one inside the queue |

Interview point: ResourceQuota stops a namespace over-asking but rejects the job; Kueue queues it and admits it when there is room, which is what batch and training users want.

## Break it and redo

1. Give team-b its own ClusterQueue with 2 GPUs in the same cohort and watch borrowing when team-a is idle.
2. Add a WorkloadPriorityClass and show a high-priority job jumping the queue.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is service quotas and budgets per team, enforced at the scheduler instead of the invoice: a shared pool, a fair-share rule, and a record of who used what. Pair it with the cost rules in `gpu/cost` for chargeback.

## Sources

- `kubernetes-sigs/kueue` docs and examples (`docs/enterprise-patterns.md`): not opened this cycle, not checked.
