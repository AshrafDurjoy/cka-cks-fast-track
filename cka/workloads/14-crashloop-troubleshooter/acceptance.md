# Acceptance Criteria: CrashLoopBackOff Troubleshooter (B112)

**Status: not run** (requires cluster with pods)

## Unit Tests (14 tests)
- [x] interpret_exit_code 0 (success)
- [x] interpret_exit_code 1 (application error)
- [x] interpret_exit_code 137 (OOMKilled)
- [x] interpret_exit_code 143 (SIGTERM)
- [x] interpret_exit_code 139 (SIGSEGV)
- [x] get_container_status CrashLoopBackOff
- [x] get_container_status OOMKilled
- [x] diagnose_crashloop OOM
- [x] diagnose_crashloop config error
- [x] diagnose_crashloop segfault
- [x] get_recommendations OOM
- [x] get_recommendations app error
- [x] has_resource_limit true
- [x] has_resource_limit false

## Shell Tests (3 tests)
- [x] integration.sh: crashloop_analyzer.py runs correctly
- [x] functional.sh: analysis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/workloads/14-crashloop-troubleshooter/tests/test_crashloop_analyzer.py -v
bash cka/workloads/14-crashloop-troubleshooter/tests/integration.sh
bash cka/workloads/14-crashloop-troubleshooter/tests/functional.sh
bash cka/workloads/14-crashloop-troubleshooter/tests/e2e.sh

# Or via make
make offline
```

## References
- Debugging Pods: https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/
