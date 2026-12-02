# Acceptance Criteria: Certificate/TLS Troubleshooter (B113)

**Status: not run** (requires cluster with certificates)

## Unit Tests (14 tests)
- [x] check_cert_status expired
- [x] check_cert_status critical (<7 days)
- [x] check_cert_status warning (<30 days)
- [x] check_cert_status valid
- [x] parse_kubeadm_certs_output
- [x] get_component_certs apiserver
- [x] get_component_certs etcd
- [x] diagnose_cert_error x509 expired
- [x] diagnose_cert_error unknown CA
- [x] diagnose_cert_error TLS handshake
- [x] get_recommendations expired
- [x] get_recommendations unknown CA
- [x] get_cert_path standard
- [x] get_cert_path etcd

## Shell Tests (3 tests)
- [x] integration.sh: cert_troubleshooter.py runs correctly
- [x] functional.sh: analysis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/cluster-admin/18-cert-troubleshooter/tests/test_cert_troubleshooter.py -v
bash cka/cluster-admin/18-cert-troubleshooter/tests/integration.sh

# Or via make
make offline
```

## References
- Certificate Management with kubeadm: https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/
