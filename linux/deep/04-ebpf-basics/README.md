# eBPF basics: ask the kernel what is happening (M26)

Lab: kind-cka on the M1 (free, if the Colima kernel has BTF and tracepoints; not checked). Namespace `lnx-deep-04`.
Status: not run

## Scenario

Something on `cka-worker` is opening files thousands of times a second. Without restarting anything or adding a sidecar, count `openat` system calls per process with bpftrace and name the culprit in `answer.txt`.

## Solution

```bash
./setup.sh
./solution.sh                  # bpftrace in a privileged node debug pod, 5-second count
echo cat > answer.txt
./verify.sh
```

Fallback if the debug pod cannot load programs: `colima ssh`, install bpftrace in the VM (package name not checked), run the same one-liner there.

## Explanation

| One-liner | Answers |
| --- | --- |
| `tracepoint:syscalls:sys_enter_openat { @[comm] = count(); }` | Who opens files most |
| `tracepoint:syscalls:sys_enter_execve { printf("%s %s\n", comm, str(args->filename)); }` | What is being started (crash loops, cron storms) |
| `kprobe:tcp_retransmit_skb { @[comm] = count(); }` | Who retransmits (network trouble) |
| `tracepoint:oom:mark_victim { printf("%d\n", args->pid); }` | OOM kills as they happen |
| `profile:hz:99 { @[kstack] = count(); }` | Where the CPU spends kernel time |

Parts: a small program is verified by the kernel, attached to a hook (tracepoint, kprobe, uprobe), and writes into maps that the user-space tool reads. Cilium, Falco and Pixie use the same mechanism. The CKS runtime domain (Falco) is built on it.

## Break it and redo

1. Change the loop to `ls /` and find it with the execve one-liner instead.
2. Add a filter `/comm == "cat"/` and print file names with `str(args->filename)`.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

CloudTrail for the kernel: an audit stream you can query without changing the workload. Same rule applies: filter at the source or the volume drowns you.

## Sources

- bpftrace reference guide and one-liner tutorial (github.com/bpftrace/bpftrace): not opened this cycle, not checked. Image tag `quay.io/iovisor/bpftrace:v0.21.2` and its arm64 build not checked (`docs/images.md`).
- Kubernetes docs "Debugging Kubernetes Nodes With Kubectl" (`--profile=sysadmin`): not opened this cycle, not checked.
