# Acceptance and test map: B89 who dies

Status: unit, integration and performance run on the build laptop. The functional test compares the `oom_score_adj` formula with a real kubelet on kind and was not run. The preemption and eviction rules come from snippets and were not compared with a real node.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | QoS, oom_score_adj, OOM order, eviction order, preemption, input, report (21) | `python3 cka/workloads/10-who-dies/tests/test_who_dies.py` | Build laptop | Pass |
| Integration | Fixture through the command line: three orders differ, the lesson line is present, bad input refused | `cka/workloads/10-who-dies/tests/integration.sh` | Build laptop | Pass |
| Functional | Real `oom_score_adj` of a Guaranteed, a Burstable and a BestEffort pod against the formula | `cka/workloads/10-who-dies/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Cluster check, integration, functional | `cka/workloads/10-who-dies/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 500 pods ordered three ways in under 1 s (fake data) | `test_who_dies.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a high priority pod with a 128Mi memory request and a low priority pod with a 16Gi request | the node runs out of memory | the OOM killer picks the high priority pod first (997 against 500), and you can explain why | `python3 cka/workloads/10-who-dies/who_dies.py cka/workloads/10-who-dies/fake/scenario.json` |
| 2 | the same node | the kubelet evicts | the pod over its request with the lowest priority goes first, the pod within its request goes last | same |
| 3 | a pending pod that needs a core and 6 GiB | the scheduler preempts | it removes the lowest priority pod that frees enough, and warns if a PDB would break | same |
| 4 | an interviewer asks "who decides which pod dies when a node is out of memory?" | you answer in 3 minutes | three deciders with different rules: scheduler preemption (priority, at admission), kubelet eviction (over request, priority, overshoot), kernel OOM killer (oom_score_adj from QoS and request, ignores priority) | spoken |
| 5 | an interviewer asks "how do you protect a critical pod?" | you answer in 2 minutes | PriorityClass for scheduling and eviction, Guaranteed QoS (request equal to limit) for the kernel, PDB for voluntary disruption, and a priority class that cannot be used by anyone | spoken |

Not checked: the eviction ranking (oneuptime snippet), the oom_score_adj formula (memory, checked by the functional test once run), event reason names, and the scheduler's real victim selection.
