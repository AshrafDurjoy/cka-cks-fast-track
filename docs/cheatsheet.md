# Exam speed cheatsheet

```bash
alias k=kubectl
export do="--dry-run=client -o yaml"
export now="--force --grace-period 0"
source <(kubectl completion bash); complete -o default -F __start_kubectl k
```

vim: `set ts=2 sw=2 et`

| Task | Command |
| --- | --- |
| Make pod YAML | `k run web --image=nginx $do > p.yaml` |
| Make deployment YAML | `k create deploy web --image=nginx --replicas=3 $do` |
| Expose | `k expose deploy web --port=80` |
| Field help | `k explain pod.spec.containers --recursive` |
| Switch context | `k config use-context NAME` |
| Events | `k get events --sort-by=.lastTimestamp` |
| Node broken | `systemctl status kubelet`, `journalctl -u kubelet` |
| Static pods | `/etc/kubernetes/manifests` |
| etcd backup | `ETCDCTL_API=3 etcdctl snapshot save f.db --endpoints ... --cacert ... --cert ... --key ...` |
| Can user do it | `k auth can-i get pods --as=NAME` |
