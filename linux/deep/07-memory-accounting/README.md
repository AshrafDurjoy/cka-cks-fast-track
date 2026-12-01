# 07. Container memory accounting

Lab: kind-cka (cgroup v2). Status: unit and integration tested on fixture files; the cluster scripts are not run. Facts marked "not checked" are from search snippets, not an official source.

The kernel enforces a memory limit on the container's cgroup. `free`, `docker stats` and `kubectl top` each count something different, so "memory looks free but the pod was OOMKilled" is normal. The figure that matters for OOM risk is the working set. Application memory (anon) is the figure for leak hunting. Page cache is reclaimable and usually harmless.

## Scenario

In namespace `lnx-deep-07`, pod `grower` keeps restarting with `OOMKilled`, and pod `filler` shows high memory use but is fine. Tell them apart from the cgroup files, then fix only the pod that has a real problem.

```bash
linux/deep/07-memory-accounting/setup.sh
kubectl -n lnx-deep-07 get pods
linux/deep/07-memory-accounting/snapshot.sh filler /tmp/filler-mem
python3 linux/deep/07-memory-accounting/memstat.py /tmp/filler-mem
```

## Solution

`grower` holds about 60 MB in a shell variable under a 64Mi limit, so the shell plus the data does not fit. `filler` writes a 100 MB file, which shows up as page cache under a 128Mi limit, and the kernel reclaims it when needed.

```bash
linux/deep/07-memory-accounting/solution.sh      # recreate grower with a 256Mi limit
linux/deep/07-memory-accounting/verify.sh
```

A pod's resources cannot be edited in place, so the pod is deleted and applied again.

## Files

| File | What it does |
| --- | --- |
| `memstat.py` | Reads `memory.current`, `memory.max`, `memory.high`, `memory.stat`, `memory.events` and explains them. `--trend A B SECONDS` estimates the minutes to the limit from two snapshots. |
| `snapshot.sh` | Copies those five files out of a pod with `kubectl exec`. |
| `fake/` | Three fixture groups: leak, cache-heavy, throttled. |
| `setup.sh`, `verify.sh`, `solution.sh`, `reset.sh` | The scenario. |
| `tests/`, `acceptance.md` | The six test levels. |

## Also know

- `memory.high` slows a group down with reclaim before anything is killed. The symptom is latency, not restarts.
- `memory.max` is the hard limit. Past it, the kernel OOM killer ends a process in the group.
- A group with no limit cannot hit its own OOM, but the node can still run out of memory.
- Do not read one snapshot as a trend. Take two and use `--trend`.
