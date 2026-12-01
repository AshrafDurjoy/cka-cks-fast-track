# Acceptance and test map: B75 drain and PDB readiness

Status: unit, integration and performance run on the build laptop. Functional and end to end need the M1 (kind cluster `cka`).

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Selectors, allowed-disruption maths, findings, consolidation blockers, report (29) | `python3 cka/cluster-admin/10-drain-pdb-readiness/tests/test_pdb_check.py` | Build laptop | Pass |
| Integration | Checker CLI on broken and fixed fixtures, bad input refused, lab scripts match the fixtures | `cka/cluster-admin/10-drain-pdb-readiness/tests/integration.sh` | Build laptop | Pass |
| Functional | Real drain stalls, checker explains, fix, drain finishes | `cka/cluster-admin/10-drain-pdb-readiness/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Cluster check, integration, functional | `cka/cluster-admin/10-drain-pdb-readiness/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 5,000 pods and 500 budgets checked in under 1 s (fake data) | `test_pdb_check.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | 3 Ready replicas and `minAvailable: 3` | you run `pdb_check.py` | it reports no disruption allowed | `tests/integration.sh` |
| 2 | two budgets select the same pods | you run `pdb_check.py` | it reports the overlap and says the eviction API refuses those pods | `tests/integration.sh` |
| 3 | one replica is not Ready and the budget has no room | you run `pdb_check.py` | it names the unready pod as the cause | `test_unready_pod_is_named_as_the_cause` |
| 4 | an interviewer asks "an upgrade is stuck draining a node, what do you check?" | you answer in 3 minutes | which pod is blocking (`kubectl drain` output), its budget and ALLOWED DISRUPTIONS, overlaps, unready pods, then fix the budget, not the Deployment | spoken |
| 6 | a pod with `karpenter.sh/do-not-disrupt` and a pod with no controller | you run `pdb_check.py` | both are named as warnings; the exit code stays 0 | `tests/integration.sh` (`fake/consolidation.json`) |
| 7 | an interviewer asks "Karpenter will not consolidate a node, what do you check?" | you answer in 3 minutes | NodePool budgets and consolidation policy (platform side), then pod blockers: PDBs, do-not-disrupt annotations, bare pods, unschedulable pods (workload side) | spoken |
| 5 | an interviewer asks "does a PDB protect against a node crash?" | you answer in 1 minute | no: it only guards voluntary evictions through the eviction API | spoken |

Not checked: the budget maths and percent rounding (from memory and snippets), the `karpenter.sh/do-not-disrupt` annotation (snippets; the Karpenter disruption page opened confirms the disruption order, NodePool budget fields and the `do-not-repair` annotation, but its pod-level section was cut off), and bare pods needing `--force` on drain (memory), and the lab's node and pod placement (not run).
