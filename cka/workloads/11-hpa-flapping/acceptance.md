# Acceptance and test map: B90 HPA flapping

Status: unit, integration and performance run on the build laptop. There is no cluster-level test here: the model leaves out pod start-up time, readiness and metric lag, so a real cluster would not match its timing. Lab `cka/workloads/04-hpa` is the cluster-level exercise. The defaults the model uses are from memory and not checked.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Formula, tolerance, clamps, policies, windows, flaps, report (21) | `python3 cka/workloads/11-hpa-flapping/tests/test_hpa_sim.py` | Build laptop | Pass |
| Integration | Three scenarios through the command line, advice only where there is flapping, bad input refused | `cka/workloads/11-hpa-flapping/tests/integration.sh` | Build laptop | Pass |
| Functional | Not available: see lab 04 | | | |
| End to end | Not available | | | |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | A full day (5,760 steps) simulated in under 1 s | `test_hpa_sim.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | load alternating every minute | you run the simulator with no scale-down window | about 29 flaps in 30 minutes | `python3 cka/workloads/11-hpa-flapping/hpa_sim.py oscillate` |
| 2 | the same load with a 300 s window | you compare | 0 flaps, one extra replica-hour, and you can say that is the price | same |
| 3 | a step down in load | you watch the 300 s window | replicas stay high until the window passes the old peak, then drop at once | `... step` |
| 4 | an interviewer asks "our HPA scales up and down every few minutes, what do you do?" | you answer in 3 minutes | check the metric and requests first, then behavior: scale-down stabilization window, a policy to limit the scale-down rate, keep scale-up fast, consider a different metric; explain the cost of a longer window | spoken |
| 5 | an interviewer asks "the HPA does not scale at all, what do you check?" | you answer in 2 minutes | metrics pipeline, CPU requests present, target reachable, behavior throttling, then `kubectl describe hpa` conditions and events | spoken |

Not checked: the 10% tolerance, the default windows and policies, which recommendation each window takes, and the claim that the metric is averaged against requests (memory). The formula comes from a snippet.
