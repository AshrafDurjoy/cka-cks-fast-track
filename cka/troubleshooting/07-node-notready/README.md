# 07 Node NotReady

Symptom: a node shows NotReady.

Find it:
```bash
kubectl get nodes
kubectl describe node cka-worker | grep -A8 Conditions
docker exec cka-worker systemctl status kubelet     # kind: nodes are containers
docker exec cka-worker journalctl -u kubelet --no-pager | tail
```
Fix (reference):
```bash
docker exec cka-worker systemctl start kubelet
```
Explain: the kubelet reports node health to the API server. If it stops, the node goes NotReady after about 40 seconds. On the real exam you will `ssh` to the node and use `systemctl` and `journalctl` directly.
