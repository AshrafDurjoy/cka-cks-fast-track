# Acceptance Criteria: Ingress Troubleshooter (B106)

**Status: not run** (requires cluster with ingress controller)

## Unit Tests (17 tests)
- [x] validate_ingress passes valid ingress
- [x] validate_ingress flags no rules
- [x] validate_ingress flags no backend
- [x] validate_ingress handles no host
- [x] check_backend_services passes when exists
- [x] check_backend_services flags missing service
- [x] check_backend_services flags port mismatch
- [x] check_tls_config passes valid TLS
- [x] check_tls_config flags missing secret
- [x] check_tls_config flags host mismatch
- [x] check_ingress_class passes when exists
- [x] check_ingress_class flags missing class
- [x] diagnose_error_code 404
- [x] diagnose_error_code 503
- [x] diagnose_error_code 502
- [x] get_recommendations for missing service
- [x] get_recommendations for TLS issues

## Shell Tests (3 tests)
- [x] integration.sh: ingress_analyzer.py runs correctly
- [x] functional.sh: diagnosis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/services-networking/ingress-troubleshooter/tests/test_ingress_analyzer.py -v
bash cka/services-networking/ingress-troubleshooter/tests/integration.sh
bash cka/services-networking/ingress-troubleshooter/tests/functional.sh
bash cka/services-networking/ingress-troubleshooter/tests/e2e.sh

# Or via make
make offline
```

## References
- Ingress troubleshooting: https://kubernetes.io/docs/concepts/services-networking/ingress/
