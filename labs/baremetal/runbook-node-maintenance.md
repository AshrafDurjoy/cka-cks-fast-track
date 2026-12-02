# Runbook: bare-metal node maintenance

Status: not run. Practise every step on the Lima lab (`bm-w1`) before using it on real servers. Self-healing automation (sweep cycle 4: trading SRE ads) means scripting these steps, not skipping them.

## When

Firmware or BIOS update, kernel update, failed disk, failed DIMM or GPU (XID errors), NIC errors, or a node that keeps going NotReady.

## Steps

| Step | Command | Check before moving on |
| --- | --- | --- |
| 1. Announce | Post in the ops channel: node, reason, expected time | Owner of any pinned workload knows |
| 2. Cordon | `kubectl cordon bm-w1` | `kubectl get node bm-w1` shows SchedulingDisabled |
| 3. Drain | `kubectl drain bm-w1 --ignore-daemonsets --delete-emptydir-data --timeout=10m` | No app pods left; if blocked, read which PodDisruptionBudget and talk to its owner, do not force |
| 4. Stop kubelet | `limactl shell bm-w1 -- sudo systemctl stop kubelet` | Node goes NotReady, nothing restarts on it |
| 5. Do the work | Firmware tool, `apt upgrade`, or replace the part. Disk: confirm the serial number before pulling | Vendor tool reports success |
| 6. Reboot and check | `limactl shell bm-w1 -- sudo reboot`, then `dmesg -T | grep -iE "error|fail"`, `lsblk`, `nvidia-smi` on GPU nodes | No new errors; disks and GPUs all present |
| 7. Start kubelet | `sudo systemctl start kubelet` | `kubectl get node bm-w1` Ready |
| 8. Smoke test | Run one pod pinned to the node (`nodeName: bm-w1`) | Pod Running, can reach DNS and the API |
| 9. Uncordon | `kubectl uncordon bm-w1` | New pods land on it |
| 10. Close | Note what was done, time taken, anything surprising | Ticket updated |

## Replacing a failed disk that backs local storage

1. Find which PVs live on it: `kubectl get pv -o wide` and the local-path or OpenEBS node mapping.
2. Those volumes are lost with the disk unless the app replicates (StatefulSet with 3 replicas, or a database with its own replicas). Restore from backup if not.
3. Delete the dead PVs and PVCs, let the StatefulSet recreate them on healthy storage.

## When to give up and replace the node

The same node fails the smoke test twice, or shows hardware errors after the repair. Drain it, remove it (`kubectl delete node`), and rebuild it from scratch with the Ansible role (`labs/ansible`) plus `kubeadm join`.
