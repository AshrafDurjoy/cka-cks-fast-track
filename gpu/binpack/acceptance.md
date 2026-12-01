# Acceptance: B43 GPU bin-packing

Status: not run. Ashraf ticks each line on the M1 after running its command.

| # | Given | When | Then | Proving command | Done |
| --- | --- | --- | --- | --- | --- |
| 1 | 2 nodes with 8 GPUs each and the default scheduler | two 4-GPU pods then one 8-GPU pod are created | the 8-GPU pod stays Pending with `Insufficient nvidia.com/gpu` | `gpu/binpack/01-fragmentation/setup.sh && kubectl -n gpu-binpack-01 describe pod big` | |
| 2 | the same cluster | the gpu-pack scheduler runs and the pods are recreated with it | both 4-GPU pods share one node and the 8-GPU pod runs | `gpu/binpack/01-fragmentation/solution.sh && gpu/binpack/01-fragmentation/verify.sh` | |
| 3 | the scenario | it runs end to end | verify fails before the fix and passes after | `scripts/run-scenario.sh gpu/binpack/01-fragmentation` | |
| 4 | the simulator | the default mix is compared | pack places more 8-GPU jobs than spread, and the README explains why job count misleads | `python3 gpu/binpack/sim.py && python3 gpu/binpack/tests/test_perf.py` | |
| 5 | an interviewer asks "why is GPU utilisation low?" | you answer from this lesson | you name whole-GPU requests, fragmentation, aggregate-quota admission, and the fix options (packing, gang scheduling, MIG or DRA) in under 2 minutes | Record yourself | |
