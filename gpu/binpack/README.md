# GPU bin-packing and fragmentation (backlog B43)

Lab: kind-cka on the M1 with fake GPUs. Free. Namespace `gpu-binpack-01`.
Status: not run on a cluster. Unit and performance tests pass on the build laptop. Scheduler config field names, RBAC role names and the scheduler image tag are not checked.

## Scenario

A neocloud ad asks for "GPU scheduling and capacity efficiency (fragmentation, bin-packing, right-sizing)" (Together AI, snippet in `docs/sweep-log.md`). Two nodes have 8 GPUs each. Two 4-GPU jobs land one per node, and an 8-GPU job waits even though 8 GPUs are free. Fix it by packing.

## Solution

```bash
python3 gpu/binpack/sim.py --nodes 2 --gpus 8 --jobs 4,4,8      # see the problem in numbers
gpu/binpack/01-fragmentation/setup.sh                            # big stays Pending
gpu/binpack/01-fragmentation/solution.sh                         # second scheduler gpu-pack, pods recreated
gpu/binpack/01-fragmentation/verify.sh
```

## Explanation

| Part | Job |
| --- | --- |
| Default scoring (LeastAllocated) | Picks the emptiest node: good for spreading load, bad for whole-node GPU jobs |
| `MostAllocated` on `nvidia.com/gpu` | Picks the fullest node that fits, keeping whole nodes free |
| Second scheduler profile `gpu-pack` | GPU pods opt in with `schedulerName`; everything else keeps the default |
| Kueue aggregate quota | Admits an 8-GPU pod when 4 + 4 are free, so it is admitted but cannot schedule (Kueue docs, snippet) |
| Other fixes | Gang scheduling (Kueue all-or-nothing, Volcano), MIG or time-slicing for small jobs (`gpu/scheduling`), DRA (B47) |

The performance test found a trap. Under overload, spreading places more jobs in total, because small jobs fill every gap. Packing places more 8-GPU jobs. Count the jobs that need whole nodes, and GPU-hours used, not jobs placed.

| Simulator, default mix (10 jobs, 4 nodes of 8) | Placed | Waiting | Stranded GPUs |
| --- | --- | --- | --- |
| spread | 8 | two 8-GPU jobs | 16 |
| pack | 10 | none | 0 |

## Tests

| Level | File | Ran where | Result |
| --- | --- | --- | --- |
| Unit | `tests/test_sim.py` (9), `tests/test_config.py` (2) | Build laptop | Pass |
| Integration | `tests/integration.sh` (real kube-scheduler with our config on kind) | M1 | Not run |
| Functional | `01-fragmentation/verify.sh` | M1, CI | Not run |
| End to end | `tests/e2e.sh` | M1 | Not run |
| Acceptance | `acceptance.md` | M1, Ashraf | Not run |
| Performance | `tests/test_perf.py` (1,000 jobs under 2 s; pack places more 8-GPU jobs) | Build laptop | Pass |

## Break it and redo

1. Change the GPU weight to 1 and the CPU weight to 10 and see packing stop working for GPUs.
2. Put the 8-GPU job first and see both policies place everything: order matters, which is why queues (Kueue) help.
3. Add a third policy to `sim.py` that packs only jobs of 4 GPUs or more, and compare.

## Cloud Foundation tie-back

Capacity planning for reserved instances has the same shape: fragmented reservations leave paid capacity idle. Fill what you have before buying more, and measure stranded capacity in money.

## Sources

- Kubernetes docs "Resource Bin Packing", "Scheduler Configuration", "Configure Multiple Schedulers"; Kueue docs "All-or-nothing scheduling" (snippet seen in the sweep); NVIDIA blog on Volcano bin-packing (snippet): not opened this cycle, not checked.
