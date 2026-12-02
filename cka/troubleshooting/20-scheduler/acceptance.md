# Acceptance Criteria: Scheduler Troubleshooter (B116)

**Status: not run** (requires cluster with pods)

## Unit Tests (12 tests)
- [x] parse_scheduling_event node count
- [x] parse_scheduling_event insufficient resources
- [x] parse_scheduling_event taints
- [x] classify_scheduling_reason cpu
- [x] classify_scheduling_reason memory
- [x] classify_scheduling_reason taints
- [x] classify_scheduling_reason affinity
- [x] diagnose_scheduling_failure resources
- [x] diagnose_scheduling_failure taints
- [x] diagnose_scheduling_failure volume
- [x] get_recommendations resources
- [x] get_recommendations taints

## Shell Tests (3 tests)
- [x] integration.sh: scheduler_troubleshooter.py runs correctly
- [x] functional.sh: analysis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/troubleshooting/20-scheduler/tests/test_scheduler_troubleshooter.py -v
bash cka/troubleshooting/20-scheduler/tests/integration.sh

# Or via make
make offline
```

## References
- Debugging Scheduler: https://kubernetes.io/docs/tasks/debug/debug-cluster/
