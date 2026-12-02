# Kubelet Troubleshooter

Diagnose kubelet issues on worker/control plane nodes.

## Quick Reference

**Config Paths:**
| File | Path |
|------|------|
| Config | /var/lib/kubelet/config.yaml |
| Kubeconfig | /etc/kubernetes/kubelet.conf |
| Bootstrap | /etc/kubernetes/bootstrap-kubelet.conf |
| PKI | /var/lib/kubelet/pki/ |

## Troubleshooting Steps

```bash
# 1. Check status
systemctl status kubelet

# 2. View logs
journalctl -u kubelet -n 50

# 3. Check config
cat /var/lib/kubelet/config.yaml

# 4. Restart
systemctl restart kubelet
```

## Common Issues
- Certificate expired: Regenerate with kubeadm
- API connection: Check network and kubeconfig
- CNI error: Check /etc/cni/net.d/ and /opt/cni/bin/
