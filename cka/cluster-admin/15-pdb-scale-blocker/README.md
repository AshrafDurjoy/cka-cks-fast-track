# PDB Scale-Down Blocker Detector (B99)

Identifies PodDisruptionBudgets blocking Cluster Autoscaler scale-down.

## The Problem

Cluster Autoscaler removes underutilized nodes to save costs. But it cannot
evict pods if doing so would violate a PDB. When a PDB has zero disruptions
allowed, the entire node is locked from removal.

Common causes:
1. minAvailable equals replica count (no room for eviction)
2. Pods are unhealthy (currentHealthy < desiredHealthy)
3. maxUnavailable set to 0

## Usage

```bash
# Check PDBs from YAML files
python3 pdb_scale_blocker.py pdbs/*.yaml

# Check from kubectl output (JSON)
kubectl get pdb -A -o json | python3 pdb_scale_blocker.py

# JSON output for scripting
python3 pdb_scale_blocker.py --json pdbs.yaml
```

## Example Output

```
Total PDBs: 5
Blocking: 1

Blocking PDBs:
  prod/db-pdb
    Reason: At minimum: 2 pods, 2 required healthy
    Healthy: 2/2
    Fix: Scale workload to at least 3 replicas (currently 2)
```

## Fixes

| Situation | Fix |
|-----------|-----|
| Replicas equal minAvailable | Scale up workload by 1+ replicas |
| maxUnavailable = 0 | Set to at least 1 or 10% |
| Unhealthy pods | Fix pod issues (crashloop, resources, scheduling) |
| Single replica with PDB | Either remove PDB or scale to 2+ replicas |

## Why This Matters

1. **Cost**: Blocked scale-down keeps nodes running at low utilization
2. **Upgrades**: Node drains block cluster upgrades
3. **Spot/Preemptible**: Graceful migration blocked by tight PDBs

## CKA Exam Relevance

PodDisruptionBudgets are covered in:
- Cluster maintenance (node drains)
- Application availability during upgrades
- Troubleshooting pod eviction failures

## Tests

```bash
# Unit tests (20)
python3 tests/test_pdb_scale_blocker.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline checker only.** For live cluster analysis:

```bash
kubectl get pdb -A -o json | python3 pdb_scale_blocker.py --json
```
