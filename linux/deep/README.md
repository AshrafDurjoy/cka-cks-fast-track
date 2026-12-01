# Linux internals and network stack depth (roadmap M26, months 5-12)

Status: not run. All five lessons run free on the M1 (Colima plus kind); lesson 04 depends on the Colima kernel supporting bpftrace (not checked). Trading-firm ads required Linux in 5 of 6 (`docs/employers.md`), and Google SRE and Meta PE loops go "to bedrock" on Linux (`docs/research/hiring-bar.md`).

| Lesson | Topic | Namespace |
| --- | --- | --- |
| `01-cgroups-v2` | Limits as kernel files, throttling, OOM | lnx-deep-01 |
| `02-namespaces` | What a container is, shared PID namespace, nsenter | lnx-deep-02 |
| `03-tcp-conntrack` | TCP states, port exhaustion, safe sysctls, conntrack | lnx-deep-03 |
| `04-ebpf-basics` | bpftrace one-liners on a live node | lnx-deep-04 |
| `05-perf-flamegraph` | perf sampling and flame graphs | lnx-deep-05 |
| `06-log-hunt` | timed live log hunt with a grader (production engineer round) | none (files only) |
| `07-memory-accounting` | Working set vs page cache vs anon, memory.high, OOM kills | lnx-deep-07 |

Start with `linux/README.md` (request trace, signals, OOM), then these in order. One lesson a week alongside the coding gate.
