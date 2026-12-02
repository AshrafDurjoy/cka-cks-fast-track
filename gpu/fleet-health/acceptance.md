# Acceptance and test map: B56 GPU fleet health and RMA

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1 (kind, fake logs).

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Classifier and planner (15), agent and remediator (7), RBAC (2) | `python3 gpu/fleet-health/tests/test_health.py`, `test_agent.py`, `test_rbac.py` | Build laptop | Pass |
| Integration | Fake kernel log to condition to cordon and drain plan, RMA text | `gpu/fleet-health/tests/integration.sh` | Build laptop | Pass |
| Functional | A kind worker gets GPUHealthy=False and is cordoned and drained | `gpu/fleet-health/tests/functional.sh` | M1 (kind) | Not run |
| End to end | Two faulty workers, budget of one: the free one drains, the training one waits for a checkpoint | `gpu/fleet-health/tests/e2e.sh` | M1 (kind) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 100,000 signals classified under 1 s | `test_health.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a kernel log with Xid 13 and Xid 79 | the agent reads it | the node is GPUHealthy=False, action drain, both reasons listed | `python3 agent.py --node gpu-a1 --log fake/kern.log` |
| 2 | Xid 79 twice in three days on one node | it is classified | action is RMA and the ticket text has the evidence list | `test_repeat_within_a_week_escalates_to_rma` |
| 3 | 5 bad nodes in a 20-node pool | remediation plans | 2 drain now, 3 wait for budget | `test_drain_budget_per_pool` |
| 4 | an interviewer asks "how do you run health for 10,000 GPUs?" | you answer in 5 minutes | detect (DCGM, Xid, burn-in), decide (table, escalation), act safely (budget, checkpoint guard, PDBs), close the loop (RMA, verify, return to pool), measure (MTTR, good-GPU hours) | README, spoken |
