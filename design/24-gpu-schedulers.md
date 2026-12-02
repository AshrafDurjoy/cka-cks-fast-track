# Design 24: choosing a GPU batch scheduler

Status: not run. 30-minute spoken design, backed by `gpu/scheduler-bakeoff` (simulator tested; cluster bake-off not run). Comparisons come from sweep snippets and are not checked.

## The question behind the question

"Which scheduler?" is really three questions: who decides **whether** a job may start (admission and quota), who decides **where** its pods go (placement), and what happens when a big job and many small jobs compete (gang, backfill, preemption).

| Option | Replaces kube-scheduler? | Strong at | Watch out for |
| --- | --- | --- | --- |
| Kueue | No (admission on top) | quotas, fair sharing, cohorts, gang admission, TAS, MultiKueue, cluster autoscaler integration | placement is still kube-scheduler's; pair with TAS for topology |
| Volcano | Yes (own scheduler) | batch and HPC depth, PodGroups, many frameworks | a second scheduler to run and upgrade |
| KAI Scheduler | Yes (own scheduler) | GPU-first: gang, fair share, topology, GPU sharing; the engine of open-source Run:ai | newer; check maturity for your scale |
| YuniKorn | Yes | hierarchical multi-tenant queues with a UI | another control plane |
| Slurm with Slinky | Bridges | teams that already run Slurm | two worlds to govern |

## What the simulator shows (run it)

```bash
python3 gpu/scheduler-bakeoff/trace.py --jobs 400 --seed 2 > /tmp/tr.json
python3 gpu/scheduler-bakeoff/sim.py /tmp/tr.json --nodes 8
```

On that busy trace, strict FIFO with gangs ran at 79% GPU use with a median wait of about 47 hours; backfill ran at 98% with a median of about 2 hours. A constructed trace in the tests shows the price: under backfill a 64-GPU gang waits for a whole stream of small jobs (over 1,500 s), under FIFO it starts at 100 s. Real schedulers sit between these: backfill with reservations or priorities so big jobs are not starved.

## Recommendation shape

1. Start with **Kueue** on kube-scheduler: least new machinery, quotas and gang admission solve most pain (B62, B69).
2. Add **TAS** when big jobs are network bound (B55 all-reduce model).
3. Move to **KAI** or **Volcano** only when a measured problem needs their placement features (GPU sharing at scale, HPC framework support), and prove it with the bake-off on your own trace.
4. Whatever you pick: protect big jobs from starvation (reservations, priority aging) and measure queue wait p95 per job size.

## Sources

- KAI, Volcano, Kueue, YuniKorn, Slurm comparison guides and the kwok laptop comparison lab (snippets, sweep 65); kwok install (opened, sweep 66); Kueue TAS concepts (opened, sweep 50).
- Simulator numbers: `gpu/scheduler-bakeoff/sim.py` on seed 2, 8 nodes (this repo).
