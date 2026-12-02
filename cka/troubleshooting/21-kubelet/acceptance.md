# Acceptance Criteria: Kubelet Troubleshooter (B117)

**Status: not run** (requires cluster with kubelet)

## Unit Tests (11 tests)
- [x] parse_systemctl_status running
- [x] parse_systemctl_status stopped
- [x] parse_systemctl_status failed
- [x] diagnose_kubelet_error cert expired
- [x] diagnose_kubelet_error api connection
- [x] diagnose_kubelet_error config error
- [x] diagnose_kubelet_error cni
- [x] get_config_path config
- [x] get_config_path kubeconfig
- [x] get_recommendations cert
- [x] get_recommendations api

## Shell Tests (3 tests)
- [x] integration.sh: runs correctly
- [x] functional.sh: analysis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
python3 cka/troubleshooting/21-kubelet/tests/test_kubelet_troubleshooter.py -v
make offline
```
