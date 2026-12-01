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

`etcd-backup-restore.md` is the older command note for scenario 01.

Upgrades cannot be undone with kubeadm. Scenarios 02 and 03 reset by rebuilding the lab (`CONFIRM_REBUILD=1`), about 15 minutes.

`labs/versions.env` pins the upgrade drill to v1.33 then v1.34. The exam is based on v1.37 (verified 2026-12-01). Bump both values once kind node images and pkgs.k8s.io repos exist for the newer minors (not checked).
