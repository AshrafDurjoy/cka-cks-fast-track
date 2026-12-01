# Ansible: prepare kubeadm nodes, tested with Molecule (backlog B38)

Lab: free on the M1. Molecule runs in Docker (Colima); the real run targets the Lima VMs from `labs/kubeadm`.
Status: not run. YAML parses here; Ansible, Molecule and ansible-lint were not run. Module and Molecule option names are from memory, not checked.

## Scenario

6 of 24 ads require Ansible, Puppet or Salt, mostly trading firms and bare-metal roles (`docs/research/ads.md`). Turn the manual node preparation from the kubeadm lab into an idempotent role, prove it with Molecule, then run it against real VMs. `kubeadm init` and `join` stay manual because they are the CKA skill.

## Solution

```bash
cd labs/ansible
ansible-galaxy collection install -r requirements.yml
(cd roles/k8s_node && molecule test)                    # create, converge, idempotence, verify, destroy
ansible-lint
ansible-playbook -i inventory.ini site.yml --check --diff   # what would change
ansible-playbook -i inventory.ini site.yml                  # do it
ansible-playbook -i inventory.ini site.yml                  # second run: changed=0
```

## Explanation

| Task | Why kubeadm needs it |
| --- | --- |
| Swap off (now and in fstab) | The kubelet refuses to start with swap on by default |
| `overlay`, `br_netfilter` modules | Container filesystems; bridged pod traffic visible to iptables |
| `ip_forward`, `bridge-nf-call-iptables` | Pods route through the node; kube-proxy rules must see bridged packets |
| containerd with `SystemdCgroup = true` | The kubelet and the runtime must use the same cgroup driver |
| Repo pinned to `v1.36` | `apt upgrade` cannot jump minors; upgrades are a deliberate drill |
| Hold kubeadm, kubelet, kubectl | Same reason, at package level |
| `k8s_node_in_container` | Molecule's container cannot change kernel settings, so those steps are skipped and the verify checks files instead |

Idempotence is the test that matters: the second run must report `changed=0`. `creates:` on the shell tasks and `cache_valid_time` on apt are what make that true.

## Break it and redo

1. Remove `creates:` from the containerd config task and watch `molecule test` fail at idempotence.
2. Change `k8s_node_minor` to 1.37 and use the role to drive the upgrade drill in `cka/cluster-admin/02-upgrade-control-plane`.
3. Rewrite the sysctl task with `ansible.posix.sysctl` and compare the diff output.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

The same node baseline would be baked into an AMI (Packer plus this role) or applied by SSM State Manager across a fleet. Config as tested code beats a wiki page of steps.

## Sources

- Ansible docs (builtin modules, `community.general.modprobe`, `dpkg_selections`), Molecule docs (docker driver, test sequence), Kubernetes docs "Installing kubeadm" and "Container Runtimes": not opened this cycle, not checked.
