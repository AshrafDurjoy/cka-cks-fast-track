# Acceptance Criteria: Container Runtime Troubleshooter (B114)

**Status: not run** (requires cluster with containerd/CRI-O)

## Unit Tests (14 tests)
- [x] detect_runtime containerd
- [x] detect_runtime cri-o
- [x] detect_runtime docker
- [x] diagnose_runtime_error CRI v1
- [x] diagnose_runtime_error socket not found
- [x] diagnose_runtime_error sandbox failure
- [x] diagnose_runtime_error CNI
- [x] get_crictl_command ps
- [x] get_crictl_command pods
- [x] get_crictl_command inspect
- [x] get_recommendations CRI version
- [x] get_recommendations socket
- [x] get_socket_path containerd
- [x] get_socket_path cri-o

## Shell Tests (3 tests)
- [x] integration.sh: runtime_troubleshooter.py runs correctly
- [x] functional.sh: analysis logic works
- [x] e2e.sh: JSON output works

## Portable Run
```bash
# From repo root
python3 cka/troubleshooting/19-container-runtime/tests/test_runtime_troubleshooter.py -v
bash cka/troubleshooting/19-container-runtime/tests/integration.sh

# Or via make
make offline
```

## References
- crictl user guide: https://kubernetes.io/docs/tasks/debug/debug-cluster/crictl/
