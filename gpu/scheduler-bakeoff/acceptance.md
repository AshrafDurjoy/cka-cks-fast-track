# Acceptance and test map: B70 GPU scheduler bake-off

Status: unit, integration, functional (simulator) and performance run on the build laptop; the cluster end to end needs the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Trace, simulator (blocking, starvation, oversize), kwok nodes (7); replay and metrics (8) | `python3 gpu/scheduler-bakeoff/tests/test_bakeoff.py`, `test_replay.py` | Build laptop | Pass |
| Integration | trace, sim, replay for 3 arms (job and GPU counts), kwok YAML, install guard | `gpu/scheduler-bakeoff/tests/integration.sh` | Build laptop | Pass |
| Functional | Simulator reproduces head-of-line blocking and backfill starvation | `test_bakeoff.py` (Sim) | Build laptop | Pass |
| End to end | Each arm on a fresh kind cluster with a kwok fleet, same trace, comparison table | `ARMS="kueue volcano kai" gpu/scheduler-bakeoff/tests/e2e.sh` (versions pinned) | M1 (kind, network) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 1,000 jobs through both policies under 1 s (measured 0.31 s) | `test_bakeoff.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a busy seeded trace on 8 nodes | you compare fifo and backfill | you quote use and median wait for each and explain the gap | `sim.py` |
| 2 | a 64-GPU gang behind a stream of 1-GPU jobs | backfill runs | the gang starves; you name two fixes (reservation, priority aging) | `test_backfill_can_starve_big_gangs` |
| 3 | the kwok fleet on the M1 | you run two arms | you have a table of wait p50 and p95 per arm from the same trace | `tests/e2e.sh` |
| 4 | an interviewer asks "Kueue, Volcano or KAI for our 2,000 GPUs?" | you answer in 5 minutes | admission vs placement, start with Kueue, add TAS, move only for a measured need, protect big jobs | `design/24-gpu-schedulers.md`, spoken |
