# Design 04: a GPU training cluster scheduler

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- 2,000 GPUs (250 nodes of 8), shared by 6 research teams.
- Job sizes from 1 GPU (experiments) to 512 GPUs (one large run that must start all at once).
- Fair share by team quota, with borrowing when others are idle; urgent jobs can preempt.
- Out of scope: the training code itself, model storage (design 05).

## Numbers

| Item | Working |
| --- | --- |
| Node cost (assumed) | about £20 per GPU-hour, so 2,000 GPUs is about £40,000 per hour |
| 1% idle | 20 GPUs, about £400 per hour wasted: utilisation is the main metric |
| Large job gang | 512 GPUs = 64 full nodes, all or nothing |
| Topology | 8 GPUs per node on NVLink; nodes in blocks of 32 on one network spine (assumed) |

## Design

- Kueue (or Slurm, compared in B33) admits jobs against team quotas in a shared cohort; borrowing on, preemption by priority.
- Gang scheduling: a job is admitted only when all its pods can be placed (Kueue all-or-nothing, or JobSet).
- Topology-aware placement: pack large jobs into one network block; small jobs fill fragments on other nodes.
- Node health: a health agent (DCGM diagnostics, NCCL test) taints bad nodes before they join a gang.
- Accounting: GPU-hours per team from the scheduler, joined to cost (design 19).

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| One GPU fails mid-run | Whole 512-GPU job stalls | Checkpoint often, restart on spare nodes, keep a hot spare pool |
| Fragmentation | Small jobs block every node, large job never starts | Reserve blocks for gangs, backfill only short jobs |
| Starvation | One team's big jobs never admitted | Fair share with aging; quota guarantees per team |
| Preemption storms | Lost work | Preempt only jobs with fresh checkpoints, cap preemptions per hour |

## Trade-offs

Utilisation versus wait time; strict quotas versus borrowing; Kubernetes-native (Kueue, operators, one stack) versus Slurm (mature gang scheduling, familiar to researchers).

## Spoken-review checklist

- [ ] Said the cost of idle GPUs in money
- [ ] Explained gang scheduling and fragmentation
- [ ] Named a node health check before admission
- [ ] Made a choice between Kueue and Slurm with a reason

## Sources

- Kueue docs (all-or-nothing, cohorts, preemption), Kubernetes JobSet docs: not opened this cycle, not checked.
