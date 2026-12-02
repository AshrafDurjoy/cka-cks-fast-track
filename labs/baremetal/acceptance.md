# Acceptance: B45 bare-metal Kubernetes

Status: not run. Ashraf ticks each line on the M1.

| # | Given | When | Then | Proving command | Done |
| --- | --- | --- | --- | --- | --- |
| 1 | no VMs | the lab is built | 3 nodes Ready in under 15 minutes | `labs/baremetal/tests/e2e.sh` (prints the time) | |
| 2 | the cluster | a LoadBalancer Service is created | it gets an IP from lab-pool and answers from a node | `labs/baremetal/verify.sh` | |
| 3 | the cluster | a PVC is created with local-path | it binds and a pod writes to it | `labs/baremetal/tests/integration.sh` | |
| 4 | traffic on web | bm-w1 is drained, maintained and uncordoned per the runbook | web keeps answering and pods return to bm-w1 | `e2e.sh` (second verify) | |
| 5 | an interviewer asks what changes without a cloud | you answer from this lab | you cover LoadBalancer IPs (MetalLB), storage (local disks, replication), node lifecycle (drain, firmware, replace), and provisioning (Ansible, Cluster API) | Record yourself | |
