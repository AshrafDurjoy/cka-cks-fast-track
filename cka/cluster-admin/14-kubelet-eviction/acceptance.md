# Acceptance for B92 (kubelet eviction)

Tick each line after you run it on your own Mac.

- [ ] `python3 cka/cluster-admin/14-kubelet-eviction/tests/test_evict_cfg.py` ends with OK.
- [ ] `evict_cfg.py fake/good.yaml --memory 16Gi` prints allocatable 15,184Mi and exits 0.
- [ ] `evict_cfg.py fake/bad.yaml` shows 1 error and 5 warnings and exits 1.
- [ ] You can say what a hard and a soft threshold each do, and why a soft one needs a grace period.
- [ ] You can work out allocatable memory for a node by hand and match the tool.
- [ ] On a cluster: `bash tests/e2e.sh` prints the tool's number beside the node's own allocatable (not run here).
