# DNS Troubleshooter (B110)

Diagnoses Kubernetes DNS and CoreDNS issues.

## Why DNS Matters

DNS is the nervous system of Kubernetes:
- Every service discovery starts with DNS
- Pod-to-pod communication uses DNS
- External API calls need DNS
- When DNS fails, everything fails

## Usage

```bash
# Analyze with demo data
python3 dns_analyzer.py

# Analyze real resolv.conf
python3 dns_analyzer.py --resolv-conf /etc/resolv.conf

# Analyze CoreDNS config
python3 dns_analyzer.py --corefile corefile.txt

# Generate service FQDN
python3 dns_analyzer.py --fqdn myservice --namespace production
# Output: myservice.production.svc.cluster.local

# JSON output
python3 dns_analyzer.py --json
```

## Common Issues

### No Nameserver
```
Pod /etc/resolv.conf has no nameserver
Check: cat /etc/resolv.conf in the pod
Fix: Verify dnsPolicy is ClusterFirst
```

### Wrong Nameserver
```
Pod using external DNS (8.8.8.8) instead of cluster DNS
Fix: Set dnsPolicy: ClusterFirst in pod spec
```

### Low ndots
```
ndots < 5 means short names skip cluster DNS
Fix: Use FQDN or set dnsPolicy correctly
```

### CoreDNS Not Running
```bash
# Check pods
kubectl get pods -n kube-system -l k8s-app=kube-dns

# Check logs
kubectl logs -n kube-system -l k8s-app=kube-dns

# Restart
kubectl rollout restart deployment/coredns -n kube-system
```

## DNS Resolution Flow

```
Pod request -> /etc/resolv.conf -> CoreDNS -> cluster.local or forward
```

1. Pod makes DNS query
2. Query sent to nameserver in /etc/resolv.conf
3. CoreDNS receives query
4. If cluster.local: resolve from K8s API
5. Else: forward to upstream DNS

## Service DNS Names

```
<service>.<namespace>.svc.cluster.local

# Examples
kubernetes.default.svc.cluster.local  # API server
web.production.svc.cluster.local      # web in production
```

## Debug Commands

```bash
# From a debug pod
kubectl run test --rm -it --image=busybox -- sh

# Then inside:
nslookup kubernetes.default
nslookup web.myns.svc.cluster.local
cat /etc/resolv.conf
```

## ndots Explained

```
# /etc/resolv.conf
options ndots:5

# With ndots:5, names with <5 dots search cluster first
# "myservice" -> myservice.default.svc.cluster.local (cluster search)
# "api.example.com" -> api.example.com (external, 2 dots < 5)

# Problem: ndots:1 means short names go external first
# "myservice" -> external DNS (no dots = external)
```

## CKA Exam Relevance

DNS debugging is core CKA:
- Understanding CoreDNS
- Service discovery
- Debugging resolution issues
- dnsPolicy configuration

## Tests

```bash
# Unit tests (15)
python3 tests/test_dns_analyzer.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline analyzer only.** Analyzes exported configs, does not connect to cluster.
