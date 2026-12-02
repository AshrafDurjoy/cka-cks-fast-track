# Acceptance Criteria: RBAC Troubleshooter (B108)

**Status: not run** (requires cluster with RBAC)

## Unit Tests (15 tests)
- [x] parse_subject user
- [x] parse_subject ServiceAccount
- [x] parse_subject group
- [x] role_allows verb
- [x] role_allows wildcard verb
- [x] role_allows wildcard resource
- [x] role_allows different apiGroup
- [x] binding_matches_subject user
- [x] binding_matches_subject ServiceAccount
- [x] check_permission allowed
- [x] check_permission denied
- [x] diagnose_forbidden no binding
- [x] diagnose_forbidden insufficient verbs
- [x] get_recommendations no binding
- [x] get_recommendations verb not allowed

## Shell Tests (3 tests)
- [x] integration.sh: rbac_analyzer.py runs correctly
- [x] functional.sh: analysis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 security/rbac-troubleshooter/tests/test_rbac_analyzer.py -v
bash security/rbac-troubleshooter/tests/integration.sh
bash security/rbac-troubleshooter/tests/functional.sh
bash security/rbac-troubleshooter/tests/e2e.sh

# Or via make
make offline
```

## References
- RBAC Authorization: https://kubernetes.io/docs/reference/access-authn-authz/rbac/
