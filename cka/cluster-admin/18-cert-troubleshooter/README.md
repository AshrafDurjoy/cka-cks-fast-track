# Certificate/TLS Troubleshooter

Diagnose Kubernetes certificate expiry and TLS issues.

## Quick Reference

**kubeadm Certificate Lifetimes:**
| Certificate Type | Default Lifetime |
|-----------------|------------------|
| CA certificates | 10 years |
| Leaf certificates | 1 year |

**Common Errors:**
- `x509: certificate has expired` - Certificate past expiry
- `certificate signed by unknown authority` - Outdated kubeconfig
- `TLS handshake timeout` - Network/connectivity issue

## Usage

```bash
# Check cert expiring in N days
python3 cert_troubleshooter.py --days 5

# Diagnose error message
python3 cert_troubleshooter.py --error "x509: certificate has expired"

# JSON output
python3 cert_troubleshooter.py --json
```

## Troubleshooting Steps

```bash
# 1. Check all certificate expiry dates
kubeadm certs check-expiration

# 2. Renew all certificates
kubeadm certs renew all

# 3. Restart control plane after renewal
# Static pods restart automatically when manifests change
systemctl restart kubelet

# 4. Update kubeconfig
cp /etc/kubernetes/admin.conf ~/.kube/config
```

## Certificate Locations

```
/etc/kubernetes/pki/
├── ca.crt                    # Cluster CA (10 years)
├── apiserver.crt             # API server cert (1 year)
├── apiserver-kubelet-client.crt
├── front-proxy-ca.crt        # Front proxy CA (10 years)
├── front-proxy-client.crt
└── etcd/
    ├── ca.crt                # etcd CA (10 years)
    ├── server.crt
    └── peer.crt
```

## CKA Exam Tips
- kubeadm certs expire after 1 year exactly
- Always run check-expiration before renewal
- Restart kubelet after renewing certificates
- Copy admin.conf to ~/.kube/config after renewal
