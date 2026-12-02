# Acceptance Criteria: Service Endpoint Troubleshooter (B104)

**Status: not run** (requires cluster with services)

## Unit Tests (19 tests)
- [x] selector_matches_pod matches correct labels
- [x] selector_matches_pod rejects wrong labels
- [x] selector_matches_pod rejects different namespace
- [x] selector_matches_pod handles no selector
- [x] analyze_endpoints detects no endpoints
- [x] analyze_endpoints detects working endpoints
- [x] is_pod_ready detects ready pod
- [x] is_pod_ready detects not-ready pod
- [x] is_pod_ready handles no conditions
- [x] check_port_match detects matching port
- [x] check_port_match detects mismatched port
- [x] check_port_match handles named port
- [x] diagnose_service detects selector mismatch
- [x] diagnose_service detects no ready pods
- [x] diagnose_service detects port mismatch
- [x] get_recommendations suggests selector fix
- [x] get_recommendations suggests readiness fix
- [x] get_recommendations suggests port fix
- [x] analyze_service returns diagnosis

## Shell Tests (3 tests)
- [x] integration.sh: svc_endpoint_analyzer.py runs correctly
- [x] functional.sh: diagnosis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/troubleshooting/17-service-endpoints/tests/test_svc_endpoint_analyzer.py -v
bash cka/troubleshooting/17-service-endpoints/tests/integration.sh
bash cka/troubleshooting/17-service-endpoints/tests/functional.sh
bash cka/troubleshooting/17-service-endpoints/tests/e2e.sh

# Or via make
make offline
```

## References
- Debugging Services: https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/
