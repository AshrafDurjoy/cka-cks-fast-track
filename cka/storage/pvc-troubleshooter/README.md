# PVC Troubleshooter (B109)

Diagnoses why PersistentVolumeClaims stay in Pending state.

## Why PVCs Stay Pending

| Cause | Description |
|-------|-------------|
| No matching PV | No PV satisfies capacity/accessModes/storageClass |
| StorageClass not found | Requested class doesn't exist |
| Capacity mismatch | Available PVs are too small |
| Access mode mismatch | PV doesn't support required mode |
| PV Released | Matching PV exists but is Released/Failed |
| WaitForFirstConsumer | Normal for this binding mode |

## Usage

```bash
# Analyze from YAML
python3 pvc_analyzer.py pvc.yaml pv.yaml storageclass.yaml

# From kubectl
kubectl get pvc,pv,sc -o yaml > resources.yaml
python3 pvc_analyzer.py resources.yaml

# JSON output
python3 pvc_analyzer.py --json pvc.yaml
```

## Example Output

```
PVC: default/data-pvc
  Issue: no_matching_pv
  Detail: No available PV matches the PVC requirements
  Recommendations:
    - Create a PersistentVolume matching the PVC requirements
    - Or install a StorageClass with dynamic provisioning
```

## Matching Requirements

A PVC binds to a PV when:
1. **Capacity**: PV size >= PVC request
2. **Access Modes**: PV supports all PVC modes
3. **Storage Class**: Names match (or both empty)
4. **Volume Mode**: Both are Filesystem or both are Block
5. **Status**: PV must be Available

## Access Modes

| Mode | Description |
|------|-------------|
| ReadWriteOnce (RWO) | One node can mount read-write |
| ReadOnlyMany (ROX) | Many nodes can mount read-only |
| ReadWriteMany (RWX) | Many nodes can mount read-write |
| ReadWriteOncePod (RWOP) | One pod can mount read-write |

## Common Fixes

### No Matching PV (Static)
```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: pv-001
spec:
  capacity:
    storage: 10Gi  # Must be >= PVC request
  accessModes:
    - ReadWriteOnce
  storageClassName: standard  # Must match PVC
  hostPath:
    path: /data/pv001
```

### No Matching PV (Dynamic)
```bash
# Install a provisioner (e.g., local-path)
kubectl apply -f https://raw.githubusercontent.com/rancher/local-path-provisioner/master/deploy/local-path-storage.yaml

# Or use cloud provider's default StorageClass
kubectl get sc
```

### StorageClass Not Found
```bash
# List available classes
kubectl get sc

# Fix PVC to use existing class
kubectl edit pvc <name>
# Change storageClassName to an existing class
```

### Released PV
```bash
# Remove claimRef to make PV Available again
kubectl patch pv <name> -p '{"spec":{"claimRef": null}}'

# Or delete and recreate the PV
```

## CKA Exam Relevance

PVC troubleshooting is core CKA:
- Understanding PVC-PV binding
- StorageClass configuration
- Access modes
- Dynamic vs static provisioning

## Tests

```bash
# Unit tests (19)
python3 tests/test_pvc_analyzer.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline analyzer only.** Analyzes exported YAML, does not connect to cluster.
