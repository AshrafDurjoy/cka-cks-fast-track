# etcd backup and restore

kind does not give a clean etcd restore drill. Practise this on a kubeadm cluster
(for example 2 Multipass or Vagrant VMs). Not run yet.

Backup (on the control-plane node):
```bash
sudo ETCDCTL_API=3 etcdctl snapshot save /tmp/etcd.db \
  --endpoints=https://127.0.0.1:2379 \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key
sudo ETCDCTL_API=3 etcdctl snapshot status /tmp/etcd.db
```
Find the cert paths: `grep -E 'cert|key|cacert' /etc/kubernetes/manifests/etcd.yaml`.

Restore:
```bash
sudo ETCDCTL_API=3 etcdctl snapshot restore /tmp/etcd.db --data-dir=/var/lib/etcd-restore
# edit /etc/kubernetes/manifests/etcd.yaml: hostPath for etcd-data -> /var/lib/etcd-restore
```
The kubelet restarts the static pod on its own. Wait, then `kubectl get pods -A`.
