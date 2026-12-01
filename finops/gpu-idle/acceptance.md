# Acceptance and test map: B60 idle GPU cost

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1 (kind with fake metrics).

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Idle detection, plan, cost (9); report and rules (4) | `python3 finops/gpu-idle/tests/test_idle.py`, `test_report.py` | Build laptop | Pass |
| Integration | Fake export to plan, team costs and dry-run calls | `finops/gpu-idle/tests/integration.sh` | Build laptop | Pass |
| Functional | Reaper annotates and scales a notebook Deployment to zero | `finops/gpu-idle/tests/functional.sh` | M1 (kind) | Not run |
| End to end | promtool check, rules loaded, functional | `finops/gpu-idle/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 100,000 samples under 1 s | `test_idle.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a GPU showing 60% GPU_UTIL but 1% SM activity | you check idleness | it counts as idle; you explain why GPU_UTIL misleads | `test_busy_engine_but_no_sm_work_still_counts_by_sm` |
| 2 | a notebook, a training job, a server and a kept pod, all idle | the reaper plans | scale, page, report, skip | `report.py fake/samples.json` |
| 3 | the fake export | you read the cost lines | research paid for 27 GPU hours and used 5.6 | `tests/integration.sh` |
| 4 | a CFO asks "why is the GPU bill so high?" | you answer in 3 minutes | allocated vs used by team, idle notebooks and stuck jobs, the reaper with grace and keep, commitments sized to the used baseline (B63) | spoken |
