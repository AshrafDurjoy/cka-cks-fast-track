# cgroups v2: what a Kubernetes limit becomes in the kernel (M26)

Lab: kind-cka on the M1 (free). Namespace `lnx-deep-01`.
Status: not run

## Scenario

Pod `capped` has `limits: cpu 250m, memory 128Mi`. Find the kernel files that enforce those limits and write their values to `answer.txt`.

## Solution

```bash
./setup.sh
kubectl -n lnx-deep-01 exec capped -- cat /sys/fs/cgroup/memory.max   # 134217728
kubectl -n lnx-deep-01 exec capped -- cat /sys/fs/cgroup/cpu.max      # 25000 100000
./solution.sh && ./verify.sh
```

## Explanation

| Kubernetes | cgroup v2 file | Meaning |
| --- | --- | --- |
| `limits.memory: 128Mi` | `memory.max` = 134217728 | Over this, the kernel reclaims, then the OOM killer kills a process in the cgroup |
| `limits.cpu: 250m` | `cpu.max` = `25000 100000` | 25 ms of CPU per 100 ms period; more is throttled, not killed |
| `requests.cpu: 100m` | `cpu.weight` | Share of CPU under contention |
| QoS class | Parent slice (`kubepods-burstable.slice`) | Guaranteed, burstable and best-effort pods sit in different trees |
| Throttling evidence | `cpu.stat` (`nr_throttled`, `throttled_usec`) | Why a pod with idle CPU on the node is still slow |
| Memory pressure | `memory.events` (`oom_kill`), `memory.pressure` | OOM counts and stall time |

Interview point: CPU limits cause latency through throttling, which is why many platforms set CPU requests but no CPU limits for latency-sensitive services.

## Break it and redo

1. Run `kubectl exec capped -- sh -c 'while :; do :; done'` and watch `nr_throttled` climb in `cpu.stat`.
2. Remove the CPU limit, recreate the pod, and read `cpu.max` again (`max 100000`).

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same as an instance type versus a burst credit balance: the hard limit is memory, the soft one is CPU, and the metrics that explain slowness live one layer below the dashboard.

## Sources

- Linux kernel docs "Control Group v2" (docs.kernel.org): not opened this cycle, not checked.
- Kubernetes docs "Resource Management for Pods and Containers": not opened this cycle, not checked.
