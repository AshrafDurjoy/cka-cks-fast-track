# Bare-metal Kubernetes on Lima VMs (backlog B45)

Lab: three Lima VMs on the M1 stand in for servers. Free. Context `bm`.
Status: config unit tests pass on the build laptop; the VMs, cluster and all other tests are not run. Lima network names, the VM interface name and all pinned versions are not checked.

## Scenario

Ads from bare-metal AI and trading platforms ask for Kubernetes on your own servers (Speechmatics "bare metal Kubernetes clusters", QRT "bare-metal quantitative trading platform"; snippets in `docs/sweep-log.md`). With no cloud there is no load balancer service, no managed disks and no auto-replacement of broken machines. Build a cluster that has answers for all three.

## Solution

```bash
python3 labs/baremetal/tests/test_config.py
labs/baremetal/up.sh                     # 3 VMs, Ansible baseline, kubeadm, flannel, MetalLB, local-path
labs/baremetal/verify.sh                 # LoadBalancer IP from the pool answers
labs/baremetal/tests/integration.sh      # nodes, DNS, CNI, storage, MetalLB together
labs/baremetal/tests/e2e.sh              # all of it from nothing, timed, plus the maintenance runbook
labs/baremetal/down.sh
```

## Explanation

| Cloud gives you | On bare metal | Here |
| --- | --- | --- |
| Load balancer for Services | MetalLB (L2 or BGP to your routers) | `metallb-pool.yaml`, L2 mode |
| Managed disks | Local disks plus replication by the app, or a storage system (Ceph, OpenEBS) | local-path provisioner |
| Machine images and auto-replace | Provisioning tools: PXE, Ansible, Cluster API with Metal3 or Tinkerbell (not built) | `labs/ansible` role, `up.sh` |
| Health-based replacement | Runbooks first, then automation | `runbook-node-maintenance.md` |
| Network | Your own switches, MTU, BGP, bonding | Lima user-v2 network |

Cluster API note: it manages clusters as Kubernetes objects (Cluster, Machine, MachineDeployment), with infrastructure providers for clouds and for bare metal (Metal3, Tinkerbell). It is how fleets of bare-metal clusters get upgraded the way `design/12` describes.

## Tests

| Level | File | Ran where | Result |
| --- | --- | --- | --- |
| Unit | `tests/test_config.py` (4) | Build laptop | Pass |
| Integration | `tests/integration.sh` | M1 | Not run |
| Functional | `verify.sh` | M1 | Not run |
| End to end | `tests/e2e.sh` | M1 | Not run |
| Acceptance | `acceptance.md` | M1, Ashraf | Not run |
| Performance | `tests/e2e.sh` rebuild under 900 s | M1 | Not measured |

## Break it and redo

1. Delete `metallb-pool.yaml` and watch Services stay `<pending>`; explain it as you would in an interview.
2. `limactl stop bm-w2` during a deploy: what happens to its pods after 5 minutes, and to local-path volumes on it?
3. Replace flannel with Cilium and compare NetworkPolicy support (`cka/networking/05`).

## Cloud Foundation tie-back

Cloud landing zones give you vending, network and guardrails by API. On bare metal each of those becomes a tool and a runbook you own, which is why trading firms hire people who know both.

## Sources

- MetalLB docs (L2 mode, IPAddressPool), kubeadm docs (init, join, cert SANs), flannel and local-path-provisioner READMEs, Lima docs (networks, show-ssh), Cluster API book: not opened this cycle, not checked.
