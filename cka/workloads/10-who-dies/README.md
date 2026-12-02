# 10. Who dies: preemption, eviction and the OOM killer

Status: unit and integration tested on made-up nodes and pods; the check against a real kubelet (`tests/functional.sh`) is not run. Facts marked "not checked" come from search snippets or memory.

When a node is short of room, three different components can decide which container dies. They use different rules, so they can pick different victims.

| Who | When | What it looks at |
| --- | --- | --- |
| scheduler preemption | a pod is pending and no node has room | priority: it removes lower-priority pods, and tries (best effort) not to break PodDisruptionBudgets. `preemptionPolicy: Never` means the pod waits instead |
| kubelet node-pressure eviction | a node is short of memory while running | first whether usage is over the request, then priority, then how far over (oneuptime snippet, not checked) |
| the Linux OOM killer | memory is gone inside the kernel or a cgroup | `oom_score_adj`, which Kubernetes sets from the QoS class and the memory request. It ignores priority |

## Files

| File | What it does |
| --- | --- |
| `who_dies.py` | Takes a node, its pods and an optional pending pod, and prints the preemption victims, the kubelet eviction order and the OOM kill order. |
| `fake/scenario.json` | A full 8 core, 32 GiB node: payments (Guaranteed), api (high priority, tiny memory request), batch (low priority, over its request), cache, and a pending pod `ingest`. |
| `tests/`, `acceptance.md` | The six test levels. |

## What the fixture shows (run it, `python3 cka/workloads/10-who-dies/who_dies.py cka/workloads/10-who-dies/fake/scenario.json`)

| Decider | First to go | Last to go |
| --- | --- | --- |
| scheduler preemption for `ingest` | batch (priority 0) | not needed beyond that |
| kubelet eviction | batch (over its request, lowest priority) | payments (within its request) |
| Linux OOM killer | **api**, the highest priority pod, because its memory request is only 128Mi (`oom_score_adj` 997) | payments (Guaranteed, -997) |

So the pod you care about most can be the first one the kernel kills. Fix: give important pods a memory request equal to their limit (Guaranteed). `oom_score_adj` then protects them (-997).

## The formula, and the check

From memory, not checked: Guaranteed and critical pods get -997, BestEffort gets 1000, and Burstable gets `min(max(2, 1000 - (1000 * memory_request) // node_memory), 999)` with integer division. `tests/functional.sh` creates one pod of each class on the kind worker, reads `/proc/1/oom_score_adj` inside each and compares it with the tool. If they differ, the formula in `who_dies.py` is wrong and the test says so. Not run yet.

## Use (not run)

```bash
python3 cka/workloads/10-who-dies/who_dies.py scenario.json
kubectl -n <ns> exec <pod> -- cat /proc/1/oom_score_adj      # the real score of a running container
kubectl get events -A --field-selector reason=Preempted        # who was preempted (reason name from memory)
```

## Limits

- Memory only for eviction and OOM. CPU is throttled, not killed, so it plays no part here.
- It models one node. Preemption on a real cluster picks among nodes (the scheduler scores them), and uses extra rules this tool does not have.
- Node-pressure eviction uses thresholds (hard and soft) set on the kubelet. The tool takes "the node is under pressure" as given.
- A pod's `oom_score_adj` is per container process. The kernel kills inside the cgroup that hit its own limit first, whatever the node-level order says.
