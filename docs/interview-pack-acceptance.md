# Acceptance and test map: B51 AI infrastructure interview pack

Status: unit, integration and performance levels run on the build laptop; the rest are for Ashraf.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | GPU scheduler (9 tests), sizing calculator (9 tests) | `python3 -m unittest coding.tests.test_gpu_scheduler tools.python.tests.test_sizing` | Build laptop | Pass |
| Integration | Blank-and-rebuild loop on the new problem, sizing CLI | `coding/tests/b51_integration.sh` | Build laptop | Pass |
| Functional | Each piece does what the interview asks: scheduler places, preempts minimally, explains failures; calculator returns a plan or None | Same unit tests, read as specs | Build laptop | Pass |
| End to end | A mock round: rebuild `gpu_scheduler` from blank in 45 minutes, then explain design 21 out loud in 10 | `coding/gate/run.sh` style timing, recorded | Ashraf | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 10,000 sizing plans under 1 s | `tools/python/tests/test_sizing.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Done |
| --- | --- | --- | --- | --- |
| 1 | a blank `coding/practice/gpu_scheduler.py` | you rebuild it cold | all 9 tests pass in under 45 minutes | |
| 2 | the 70B prompt | you size it out loud | you state weights, KV per token, concurrency, decode speed, and why TTFT is the hard part, in under 10 minutes | |
| 3 | the slow-link question | you answer | you name straggler detection, nccl-tests, NIC counters, drain and restart from checkpoint, and burn-in | |
