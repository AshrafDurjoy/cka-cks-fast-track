# Acceptance Criteria: API Server Health Checker (B115)

**Status: not run** (requires cluster with API server)

## Unit Tests (14 tests)
- [x] get_health_endpoint livez
- [x] get_health_endpoint readyz
- [x] get_health_endpoint healthz
- [x] parse_health_response OK
- [x] parse_health_response unhealthy
- [x] parse_health_response verbose
- [x] diagnose_health_failure etcd
- [x] diagnose_health_failure watch cache
- [x] diagnose_health_failure shutdown
- [x] get_recommendations etcd
- [x] get_recommendations startup
- [x] build_health_url default
- [x] build_health_url custom endpoint
- [x] build_health_url verbose

## Shell Tests (3 tests)
- [x] integration.sh: apiserver_health.py runs correctly
- [x] functional.sh: analysis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/cluster-admin/19-apiserver-health/tests/test_apiserver_health.py -v
bash cka/cluster-admin/19-apiserver-health/tests/integration.sh

# Or via make
make offline
```

## References
- API health endpoints: https://kubernetes.io/docs/reference/using-api/health-checks/
