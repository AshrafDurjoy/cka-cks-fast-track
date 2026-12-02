# Acceptance Criteria: NetworkPolicy Analyzer (B101)

**Status: not run** (requires cluster with CNI that enforces NetworkPolicies)

## Unit Tests (24 tests)
- [x] Empty podSelector matches all pods in namespace
- [x] Label selector matches pod with matching labels
- [x] Label selector does not match pod without labels
- [x] Policy does not select pod in different namespace
- [x] Policy with only ingress rules detected
- [x] Policy with only egress rules detected
- [x] Policy with both directions detected
- [x] Default deny ingress detected
- [x] Default deny egress detected
- [x] Policy with rules is not default deny
- [x] DNS allowed to kube-system detected
- [x] Policy without DNS rule detected
- [x] Pod with blocked ingress identified
- [x] Pod with blocked egress identified
- [x] Pod without policies is not isolated
- [x] Egress policy without DNS flagged
- [x] Valid policy has no errors
- [x] Exact port matches
- [x] Port range matches
- [x] Non-matching port detected
- [x] Empty ports matches all
- [x] Namespace selector matches labeled namespace
- [x] Empty namespace selector matches all
- [x] analyze_policies returns summary

## Shell Tests (3 tests)
- [x] integration.sh: netpol_analyzer.py runs correctly
- [x] functional.sh: detection logic works
- [x] e2e.sh: JSON output and multiple fixtures work

## Portable Run
```bash
# From repo root
python3 security/networkpolicy/tests/test_netpol_analyzer.py -v
bash security/networkpolicy/tests/integration.sh
bash security/networkpolicy/tests/functional.sh
bash security/networkpolicy/tests/e2e.sh

# Or via make
make offline
```

## References
- NetworkPolicy: https://kubernetes.io/docs/concepts/services-networking/network-policies/
- CKS exam: network segmentation and policy enforcement
