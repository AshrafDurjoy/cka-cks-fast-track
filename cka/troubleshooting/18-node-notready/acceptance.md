# Acceptance Criteria: Node NotReady Analyzer (B105)

**Status: not run** (requires cluster with nodes)

## Unit Tests (21 tests)
- [x] is_node_ready detects ready node
- [x] is_node_ready detects not ready node
- [x] is_node_ready handles unknown status
- [x] is_node_ready handles no conditions
- [x] get_pressure_conditions detects memory pressure
- [x] get_pressure_conditions detects disk pressure
- [x] get_pressure_conditions detects PID pressure
- [x] get_pressure_conditions returns empty when no pressure
- [x] diagnose_node detects kubelet stopped
- [x] diagnose_node detects memory pressure
- [x] diagnose_node detects disk pressure
- [x] diagnose_node detects CNI not ready
- [x] diagnose_node returns none for healthy node
- [x] get_recommendations for kubelet stopped
- [x] get_recommendations for memory pressure
- [x] get_recommendations for disk pressure
- [x] get_recommendations for CNI
- [x] get_problem_taints detects unschedulable
- [x] get_problem_taints detects not-ready
- [x] get_problem_taints ignores custom taints
- [x] analyze_node returns complete diagnosis

## Shell Tests (3 tests)
- [x] integration.sh: node_notready_analyzer.py runs correctly
- [x] functional.sh: diagnosis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/troubleshooting/18-node-notready/tests/test_node_notready_analyzer.py -v
bash cka/troubleshooting/18-node-notready/tests/integration.sh
bash cka/troubleshooting/18-node-notready/tests/functional.sh
bash cka/troubleshooting/18-node-notready/tests/e2e.sh

# Or via make
make offline
```

## References
- Debugging NotReady nodes: https://kubernetes.io/docs/tasks/debug/debug-cluster/
