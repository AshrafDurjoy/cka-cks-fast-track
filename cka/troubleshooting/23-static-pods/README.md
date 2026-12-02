# Static Pod Troubleshooter

Diagnose static pod issues on control plane nodes.

## Control Plane Static Pods

Located in `/etc/kubernetes/manifests/`:
- kube-apiserver.yaml
- kube-controller-manager.yaml
- kube-scheduler.yaml
- etcd.yaml

## Troubleshooting

```bash
# Check manifests exist
ls -la /etc/kubernetes/manifests/

# Check static pods running
crictl pods | grep -E 'apiserver|controller|scheduler|etcd'

# Check kubelet logs
journalctl -u kubelet | grep -i static
```
