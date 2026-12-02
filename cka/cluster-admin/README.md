# Cluster architecture, installation and configuration (CKA, 25% of the exam)

Status: not run. Layout and rules: `docs/conventions.md`.

| # | Task | Lab | Plan day |
| --- | --- | --- | --- |
| 01 | etcd snapshot, loss, restore | kubeadm | 9 |
| 02 | Upgrade the control plane with kubeadm | kubeadm | 10 |
| 03 | Upgrade a worker node | kubeadm, after 02 | 10 |
| 04 | Certificate expiry report and API server renewal | kubeadm | 11 |
| 05 | User with a client certificate (CSR) and RBAC | kind | 11 |
| 06 | Helm: install, upgrade, roll back (local chart) | kind | 10 |
| 07 | Kustomize: base and a prod overlay | kind | 10 |
| 08 | CRDs and custom resources, what an operator adds | kind | 10 |
| 09 | API Priority and Fairness: isolate a noisy client | kind | 15 |
| 10 | Drain blocked by PodDisruptionBudgets: find and fix with pdb_check.py | kind | 10 |
| 11 | Certificate watch: rank expiry from kubeadm and cert-manager with cert_watch.py | kubeadm | 11 |
| 12 | etcd NOSPACE alarm: read the sizes and print the recovery order with etcd_space.py | kubeadm | 9 |
| 13 | Upgrade preflight: removed APIs and the v1.37 static pod rule with preflight.py | kubeadm | 10 |
| 14 | Kubelet eviction settings and allocatable memory with evict_cfg.py | none (kind or kubeadm for the optional node check) | 6 |

`etcd-backup-restore.md` is the older command note for scenario 01.

Upgrades cannot be undone with kubeadm. Scenarios 02 and 03 reset by rebuilding the lab (`CONFIRM_REBUILD=1`), about 15 minutes.

`labs/versions.env` pins the upgrade drill to v1.36 then v1.37, matching the exam's v1.37 (verified 2026-12-01). Kind node images and pkgs.k8s.io repos for these minors are not checked; if missing, drop both by one.
