# Acceptance Criteria: DNS Troubleshooter (B110)

**Status: not run** (requires cluster with CoreDNS)

## Unit Tests (15 tests)
- [x] parse_resolv_conf standard
- [x] parse_resolv_conf multiple nameservers
- [x] check_corefile valid
- [x] check_corefile missing kubernetes plugin
- [x] check_corefile missing forward
- [x] get_service_fqdn format
- [x] get_pod_fqdn headless
- [x] diagnose_dns_config no nameserver
- [x] diagnose_dns_config wrong nameserver
- [x] diagnose_dns_config low ndots
- [x] diagnose_dns_config healthy
- [x] get_recommendations no nameserver
- [x] get_recommendations CoreDNS down
- [x] get_debug_command nslookup
- [x] get_debug_command dig

## Shell Tests (3 tests)
- [x] integration.sh: dns_analyzer.py runs correctly
- [x] functional.sh: analysis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/networking/dns-troubleshooter/tests/test_dns_analyzer.py -v
bash cka/networking/dns-troubleshooter/tests/integration.sh
bash cka/networking/dns-troubleshooter/tests/functional.sh
bash cka/networking/dns-troubleshooter/tests/e2e.sh

# Or via make
make offline
```

## References
- Debugging DNS: https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/
