# Storage scenarios (CKA, 10% of the exam)

Status: not run. Layout and rules: `docs/conventions.md`.

| # | Task | Touches cluster scope | Plan day |
| --- | --- | --- | --- |
| 01 | StorageClass with Retain, WaitForFirstConsumer, expansion; claim and mount it | StorageClass, PVs | 6 |
| 02 | Reuse a Released static PV and keep its data | PV, kind node directory | 6 |
| 03 | Share an emptyDir between an app and a log sidecar | no | 6 |
| 04 | StatefulSet with a volume per replica, headless Service | no | 6 |

The broken-state version (PVC on a missing class) is `cka/troubleshooting/14-pvc-pending`.
