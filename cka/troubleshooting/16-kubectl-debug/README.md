# 16. kubectl debug: a pod with no shell, and a pod in CrashLoopBackOff

Lab: kind-cka
Status: not run

The files are checked offline (the YAML in the scripts, and every `kubectl debug` flag against this machine's `kubectl debug --help`). The cluster scripts have not been run. Facts marked "not checked" are from search snippets, not an official source.

## Scenario

In namespace `cka-ts-16`:

- `nosh` runs the pause image, which has no shell. `kubectl exec nosh -- sh` fails. Add an **ephemeral container** with a toolbox image that shares the pod's network namespace, read the pod's IP from inside it and write it to `answer.txt` in this folder.
- `crashy` is in CrashLoopBackOff. Find out why and fix it without changing the ConfigMap.

```bash
cka/troubleshooting/16-kubectl-debug/setup.sh
```

## Solution

Run it, then read why it works.

```bash
NS=cka-ts-16
# Task 1: an ephemeral container in nosh's pod, aimed at the pause container
kubectl -n $NS debug nosh -c dbg --image=busybox:1.36.1 --target=pause -- sleep 3600
kubectl -n $NS exec nosh -c dbg -- hostname -i > cka/troubleshooting/16-kubectl-debug/answer.txt

# Task 2: read the error, then look inside a copy that does not crash
kubectl -n $NS logs crashy --previous            # cat: can't open '/config/app.conf'
kubectl -n $NS debug crashy --copy-to=crashy-debug --container=app -- sleep 3600
kubectl -n $NS exec crashy-debug -- ls /cfg /config   # the file is under /cfg, not /config
```

Fix: a Pod's volume mounts cannot be edited in place, so delete `crashy` and apply it again with `mountPath: /config`. `solution.sh` does both tasks and `verify.sh` checks them.

## Explanation

| Piece | What it does |
| --- | --- |
| `kubectl debug nosh --image=busybox:1.36.1 --target=pause` | adds an ephemeral container to the running pod without restarting it. `--target` names the container whose processes the new one should see (the flag text in `kubectl debug --help` says "target processes in this container name"). |
| `-c dbg` | names the new container so you can `exec` into it (`-c, --container` is the debug container name). |
| `hostname -i` in that container | every container in a pod shares the pod's network namespace, so it shows the pod IP. |
| `kubectl logs --previous` | the log of the container that just crashed. CrashLoopBackOff is a delay between restarts (10 seconds doubling to a 5 minute cap, from snippets), not the cause. |
| `kubectl debug --copy-to=crashy-debug --container=app -- sleep 3600` | makes a copy of the pod with that container's command replaced, so it stays up and you can look around. The original is untouched. |

An ephemeral container cannot be removed from a pod once added; it lives until the pod is deleted (from snippets). Use a copy when you do not want to leave anything in the original.

Checked in `kubectl debug --help` of the kubectl client on the build machine (v1.33.3, older than the v1.37 cluster release, so recheck on your own kubectl): a copy drops the original labels unless you pass `--keep-labels`, so a Service will not send traffic to it. `--share-processes` is on by default for a copy and `--replace` deletes the original. Profiles for the debug container are legacy (the default), general, baseline, netadmin, restricted and sysadmin: use the least privilege that works. `kubectl debug node/<name> -it --image=busybox:1.36.1` runs a pod in the node's host namespaces with the node file system at `/host`.

## Break it and redo

```bash
cka/troubleshooting/16-kubectl-debug/reset.sh
cka/troubleshooting/16-kubectl-debug/setup.sh
cka/troubleshooting/16-kubectl-debug/verify.sh   # after your fix
```

Variant: copy `crashy` with `--set-image=app=busybox:1.36.1` and a different command, then use `kubectl debug node/<node> -it --image=busybox:1.36.1` to find where the kubelet keeps the pod's logs on the node.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Like attaching a diagnostic session to a running instance that has no SSH or shell by design: you bring the tools to the workload, not the other way round. Do it with the least privilege, leave nothing behind, and record what you changed.

## Files

| File | What it does |
| --- | --- |
| `setup.sh`, `verify.sh`, `solution.sh`, `reset.sh` | The scenario. `reset.sh` deletes the namespace and `answer.txt`. |
| `tests/test_lab.py` | Offline checks on the YAML and on the kubectl flags. |
| `tests/integration.sh`, `functional.sh`, `e2e.sh`, `acceptance.md` | The six test levels. |

## Sources

- Search snippets (perfectscale, oneuptime, alexandre-vazquez, dev.to, 2026), pages not opened: what kubectl debug is for, the backoff timing, ephemeral containers staying until the pod is deleted. Everything about flags was checked against `kubectl debug --help` of kubectl v1.33.3.
