# Native gang scheduling with the Workload API (Kubernetes v1.37, Beta) (backlog B50)

Lab: kind-cka v1.37 on the M1 with fake GPUs. Free. Namespace `cka-wl-07`.
Status: not run. The feature exists and is Beta in v1.37 (release blog snippets, sweep cycle 5); the field names in `solution.sh` are NOT checked: they follow the v1.35 alpha shape and the v1.37 docs now list separate PodGroup and CompositePodGroup APIs. Check with `kubectl explain` first.

## Scenario

A 3-pod training job needs 4 GPUs per pod, and the cluster has room for only 2 such pods. Without gang scheduling, two pods start, hold 8 GPUs, and wait forever for the third. Make the scheduler treat the 3 pods as one unit: all of them or none.

## Solution

```bash
./setup.sh                           # prints the scheduling.k8s.io resources your cluster serves
kubectl explain workload.spec --recursive | head -40
kubectl explain pod.spec.workloadRef
./solution.sh                        # Workload "training" with a gang of minCount 3; pods reference it
./verify.sh                          # none of the 3 bound while only 2 fit
```

## Explanation

| Without gang | With gang (Workload API) |
| --- | --- |
| Pods scheduled one by one | The scheduler waits until all `minCount` pods of the group can be placed |
| Two pods bind and hold GPUs | No pod binds, no GPU is held |
| Third pod Pending forever | All three Pending until capacity exists, then all bind together |
| Fix needed Kueue, Volcano or a custom scheduler | Built into kube-scheduler (Beta in v1.37) |

How it fits with the rest of the repo: Kueue (`gpu/kueue`) decides when a job is admitted against quota, the Workload API makes kube-scheduler place its pods all together, and packing (`gpu/binpack`) decides where. The LeaderWorkerSet project is already designing richer groups on top (CompositePodGroup, sweep cycle 19).

Exam angle: v1.37 is the exam version, so expect "the job is half running" style questions; read the Pending pod's events first.

## Break it and redo

1. Give the nodes 6 fake GPUs each (room for 3 pods) and watch all three bind at once.
2. Set `minCount: 2` and see two pods bind: the gang is now smaller than the job.
3. Delete one node's fake GPUs while all three run and read what happens to the gang.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same rule as capacity reservations for a launch: reserve everything the launch needs or nothing, because a half-reserved launch wastes money and still fails.

## Sources

- Kubernetes v1.37 release notes (workload-aware scheduling to Beta): snippet seen in sweep cycle 5, not opened.
- Kubernetes docs "Workload API", "PodGroup API", "Gang Scheduling" (page opened 2026-12-01 but only the navigation loaded; content not checked).
- Kubernetes v1.35 blog "Introducing Workload Aware Scheduling" (snippet, sweep cycle 19).
