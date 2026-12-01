# Design 13: failure detection for large training jobs

Status: not run. 40-minute spoken design. The topic comes from a lab ad in `docs/employers.md` ("failure detection for training jobs"); numbers are invented assumptions.

## Requirements

- Training runs of 1,024 GPUs for weeks. Detect hangs, slow nodes and hardware faults within 5 minutes, and restart from the last checkpoint automatically.
- Do not kill healthy runs on false alarms.

## Numbers

| Item | Working |
| --- | --- |
| Hourly cost of the run | 1,024 x about £20 = about £20,000 per hour (assumed price) |
| A 30-minute undetected hang | about £10,000 lost |
| Hardware fault rate (assumed) | 1 GPU failure per 1,000 GPU-days, so about one per day at this size |

## Design

- Signals at three levels:
  - Job: training step counter and step time exported by every rank; a hang shows as no new steps.
  - Collective: NCCL timeouts and per-rank arrival time at all-reduce; one slow rank delays everyone.
  - Hardware: DCGM health (XID errors, ECC errors, thermal), NIC errors, kernel logs.
- A watchdog compares step time to the run's own baseline (not a fixed number) and finds the straggler rank by arrival time.
- Actions: mark the bad node, cordon it, restart the job from the latest complete checkpoint on a spare node (design 05 for checkpoints, design 04 for spares).
- Record every incident with its signature so repeated XID codes trigger node replacement.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| False positive (slow evaluation step) | Healthy run killed | Ignore known slow steps, require two signals |
| Watchdog itself down | No detection | Heartbeat on the watchdog, page if missing |
| No spares | Restart waits | Keep a spare pool sized to the fault rate |
| Silent data corruption | Loss curve diverges later | Loss-spike detector and periodic checksum of parameters |

## Trade-offs

Fast detection (more false alarms) versus safe detection (more wasted GPU time); restart whole job (simple) versus elastic training that drops a rank (complex, framework support needed).

## Spoken-review checklist

- [ ] Money per minute of a hang
- [ ] Signals at job, collective and hardware level
- [ ] Straggler detection
- [ ] Automated restart path with spares

## Free on the M1

Practise the watchdog logic with the CPU DDP run in B31 and a fake slow rank.

## Sources

- NVIDIA DCGM docs (health watches, XID errors), PyTorch distributed docs (timeouts, elastic): not opened this cycle, not checked.
