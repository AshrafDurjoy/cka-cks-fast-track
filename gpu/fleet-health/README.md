# GPU fleet health and RMA automation

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: yes, with fake kernel logs on kind nodes. Real Xid and DCGM signals need GPU nodes; see docs/m1-free-path.md. Namespace: `fleet-health`.

## Why

At thousands of GPUs, something breaks every day. AI reliability ads (labs and neoclouds) ask for exactly this loop: detect a bad GPU, move work off it safely, get it repaired, and put it back. The safety rules are what interviewers probe.

## Steps

1. **Read the table.** `health.py` maps Xid codes and other signals to none, review, reset, drain or RMA, and escalates a repeat within 7 days. The table is a teaching summary, not checked: compare it with NVIDIA's Xid catalogue before trusting it.
2. **Run the agent.** `python3 agent.py --node gpu-a1 --log fake/kern.log` prints the decision and the node-status patch it would make. The condition is `GPUHealthy`.
3. **Plan safely.** `python3 remediate.py decisions.json nodes.json` shows the drain budget (10% of a pool by default) and the checkpoint guard (never drain a job that has not saved in 30 minutes; ask it to checkpoint first). Drain uses eviction, so PodDisruptionBudgets hold.
4. **On kind.** `tests/functional.sh` flags and cordons `cka-worker`; `tests/e2e.sh` shows the budget and the guard with two workers. Both restore the nodes on exit.
5. **Least privilege.** `deploy/rbac.yaml`: the agent can only patch node status; the remediator can cordon and evict, never delete.
6. **Compare with real tools.** NVIDIA NVSentinel (cordon, drain, break-fix from health events and node conditions) and EKS node monitoring with auto-repair (AcceleratedHardwareReady condition). Say what yours lacks: burn-in after repair, vendor API integration, fleet dashboards. Then do acceptance item 4 out loud.

## Cloud Foundation tie-back

Same shape as automated account remediation: a detector (Config rule or GuardDuty finding), a decision table, a safe action with a blast-radius limit, a ticket for the human part, and evidence kept for audit.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- NVIDIA NVSentinel docs and blog, NVIDIA GPU memory error management (Xid 48 uncorrectable ECC), AWS EKS GPU node repair with Xid injection, dev.to troubleshooting guide (Xid 48, 63, 95 drain): snippets in sweep cycle 35, not opened.
- The rest of the Xid table, row remapping behaviour and the 7-day window: from memory, not checked.
