# Acceptance Criteria: Pod Pending State Analyzer (B103)

**Status: not run** (requires cluster with pending pods)

## Unit Tests (21 tests)
- [x] parse_pod_spec extracts basic pod info
- [x] parse_pod_spec extracts node selector
- [x] analyze_scheduling_event detects insufficient CPU
- [x] analyze_scheduling_event detects insufficient memory
- [x] analyze_scheduling_event detects node selector mismatch
- [x] analyze_scheduling_event detects taint not tolerated
- [x] analyze_scheduling_event detects PVC issue
- [x] diagnose_resource_fit detects pod too large
- [x] diagnose_resource_fit detects pod fits
- [x] diagnose_node_selector detects no matching nodes
- [x] diagnose_node_selector detects matching nodes
- [x] diagnose_taints detects untolerated taints
- [x] diagnose_taints allows tolerated taints
- [x] get_recommendations suggests reducing requests
- [x] get_recommendations suggests adding toleration
- [x] get_recommendations suggests checking labels
- [x] parse_resource handles millicores
- [x] parse_resource handles cores
- [x] parse_resource handles Gi memory
- [x] parse_resource handles Mi memory
- [x] analyze_pending_pod returns diagnosis

## Shell Tests (3 tests)
- [x] integration.sh: pending_analyzer.py runs correctly
- [x] functional.sh: diagnosis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/troubleshooting/16-pending-pod/tests/test_pending_analyzer.py -v
bash cka/troubleshooting/16-pending-pod/tests/integration.sh
bash cka/troubleshooting/16-pending-pod/tests/functional.sh
bash cka/troubleshooting/16-pending-pod/tests/e2e.sh

# Or via make
make offline
```

## References
- Debugging Pods: https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/
