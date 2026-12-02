# Container Runtime Troubleshooter

Diagnose containerd, CRI-O, and CRI issues.

## Quick Reference

**Runtime Sockets:**
| Runtime | Socket Path |
|---------|-------------|
| containerd | /run/containerd/containerd.sock |
| CRI-O | /var/run/crio/crio.sock |

**Common Errors:**
- `CRI v1 runtime API is not implemented` - Old containerd/disabled plugin
- `cannot connect to container runtime` - Socket/service issue
- `failed to create sandbox` - CNI or runtime issue

## Usage

```bash
# Check runtime info
python3 runtime_troubleshooter.py

# Diagnose error message
python3 runtime_troubleshooter.py --error "CRI v1 runtime API is not implemented"

# JSON output
python3 runtime_troubleshooter.py --json
```

## Troubleshooting Steps

```bash
# 1. Check runtime service
systemctl status containerd

# 2. Use crictl for debugging
crictl info                  # Runtime info
crictl pods                  # List pods
crictl ps -a                 # All containers
crictl logs <container-id>   # Container logs

# 3. Check CNI
ls /etc/cni/net.d/           # CNI config
ls /opt/cni/bin/             # CNI binaries

# 4. Check socket
ls -la /run/containerd/containerd.sock

# 5. View logs
journalctl -u containerd -n 50
```

## CRI v1 Fix

```bash
# Check containerd version
containerd --version

# Edit config
vi /etc/containerd/config.toml
# Remove: disabled_plugins = ["cri"]

# Restart
systemctl restart containerd
```

## CKA Exam Tips
- containerd is default since K8s 1.24
- crictl is the CLI for CRI runtimes
- CNI is managed by CRI runtime, not kubelet
- Always check runtime logs first
