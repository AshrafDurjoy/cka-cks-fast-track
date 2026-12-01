# perf and flame graphs: where the CPU goes (M26)

Lab: kind-cka on the M1 (free). perf runs in the Colima VM, which hosts the kind nodes. Namespace `lnx-deep-05`.
Status: not run

## Scenario

`cka-worker` is at 100% CPU. Find the process with `perf`, write its name to `answer.txt`, and save a flame graph to `work/flame.svg`.

## Solution

One-time tools (commands not checked): `colima ssh -- sudo apt-get install -y linux-tools-generic` (package depends on the VM image), and `git clone https://github.com/brendangregg/FlameGraph` on the Mac, then `export FLAMEGRAPH_DIR=<path>`.

```bash
./setup.sh
colima ssh -- sudo perf top --sort comm      # quick look: md5sum at the top
./solution.sh                                # 10 s system-wide sample, flame graph
./verify.sh
```

## Explanation

| Step | Command | Why |
| --- | --- | --- |
| What is busy now | `top`, `pidstat 1`, `perf top` | Process and function level, live |
| Sample stacks | `perf record -F 99 -a -g` | 99 Hz avoids lockstep with timers; `-g` keeps call stacks |
| Fold and draw | `stackcollapse-perf.pl`, `flamegraph.pl` | Width is time on CPU; read the widest towers |
| Kernel or user | Kernel frames vs user frames in the graph | Syscall-heavy load looks wide in kernel code |
| Containers | Same PID seen from the VM | Containers are host processes; symbols may be missing for stripped binaries |

USE method for any resource: Utilisation, Saturation, Errors. For CPU: `mpstat` utilisation, run-queue length (`vmstat r`) saturation, and throttling in `cpu.stat` (lesson 01).

## Break it and redo

1. Add a CPU limit of 200m to the pod and watch the flame graph shrink while `cpu.stat` throttling grows.
2. Profile a Python loop and see why interpreter frames hide the real function (then try `py-spy`, not checked on arm64).

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

A cost question in disguise: before buying bigger instances, prove where the cycles go. The same evidence settles "the platform is slow" arguments.

## Sources

- Brendan Gregg, "CPU Flame Graphs" and the FlameGraph repository: not opened this cycle, not checked.
- Linux `perf` wiki and man pages `perf-record(1)`, `perf-report(1)`: not opened this cycle, not checked.
