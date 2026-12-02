# Acceptance criteria

## Graceful shutdown checker (B97)

- [x] shutdown_check.py checks for preStop hook
- [x] shutdown_check.py flags short preStop sleep (< 5s)
- [x] shutdown_check.py checks terminationGracePeriodSeconds vs preStop
- [x] shutdown_check.py checks for readinessProbe
- [x] shutdown_check.py checks minReadySeconds
- [x] shutdown_check.py parses YAML files
- [x] 20 unit tests pass
- [x] Integration test runs the module
- [x] Functional test validates recommendations
- [x] E2E test runs on scenario files
- [ ] Lab with rolling update that drops connections (needs cluster)

Status: not run (needs cluster for real rolling update tests)
