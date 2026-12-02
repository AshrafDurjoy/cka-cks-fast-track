# Acceptance Criteria: External Secrets Checker (B98)

**Status: not run** (requires cluster with ESO installed)

## Unit Tests (19 tests)
- [x] check_external_secret flags missing refreshInterval
- [x] check_external_secret accepts present refreshInterval
- [x] check_external_secret flags long refreshInterval (>24h)
- [x] check_external_secret flags missing secretStoreRef
- [x] check_external_secret flags invalid secretStoreRef.kind
- [x] check_external_secret accepts SecretStore and ClusterSecretStore kinds
- [x] check_external_secret flags missing target
- [x] check_external_secret flags Orphan creationPolicy
- [x] check_external_secret flags Retain deletionPolicy
- [x] check_external_secret flags missing data/dataFrom
- [x] check_external_secret accepts dataFrom alone
- [x] check_secret_store flags missing provider
- [x] check_yaml_file parses ExternalSecret manifests
- [x] check_yaml_file parses SecretStore manifests
- [x] parse_duration_seconds handles hours, minutes, seconds
- [x] parse_duration_seconds handles combined durations
- [x] parse_duration_seconds returns None for invalid input
- [x] End-to-end: broken fixture produces expected findings
- [x] End-to-end: good fixture produces no errors

## Shell Tests (3 tests)
- [x] integration.sh: eso_check.py runs and produces expected output
- [x] functional.sh: recommendations are sensible for edge cases
- [x] e2e.sh: checker handles multiple files correctly

## Portable Run
```bash
# From repo root
python3 security/external-secrets/tests/test_eso_check.py -v
bash security/external-secrets/tests/integration.sh
bash security/external-secrets/tests/functional.sh
bash security/external-secrets/tests/e2e.sh

# Or via make
make offline
```

## References
- External Secrets Operator docs: https://external-secrets.io/
- ESO with ArgoCD: https://argo-cd.readthedocs.io/en/stable/operator-manual/secret-management/
- Zero-downtime secret rotation pattern
