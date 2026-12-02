# Acceptance Criteria: PDB Scale-Down Blocker Detector (B99)

**Status: not run** (requires cluster with Cluster Autoscaler)

## Unit Tests (20 tests)
- [x] parse_pdb_status identifies blocking PDBs (zero allowed)
- [x] parse_pdb_status identifies healthy PDBs (non-zero allowed)
- [x] parse_pdb_status detects unhealthy pods
- [x] identify_blocking_pdbs filters to only blockers
- [x] identify_blocking_pdbs handles empty list
- [x] identify_blocking_pdbs handles mixed list
- [x] calculate_slack handles minAvailable integer
- [x] calculate_slack handles maxUnavailable integer
- [x] calculate_slack handles percentage values
- [x] recommend_fix suggests scale up for tight PDBs
- [x] recommend_fix suggests maxUnavailable increase
- [x] check_pdbs returns summary with counts
- [x] find_node_blockers identifies PDBs blocking a node
- [x] selector_matches handles simple labels
- [x] selector_matches handles no match
- [x] selector_matches handles empty selector
- [x] selector_matches handles missing labels
- [x] parse_int_or_percent handles integers
- [x] parse_int_or_percent handles percentages
- [x] parse_int_or_percent rounds correctly

## Shell Tests (3 tests)
- [x] integration.sh: pdb_scale_blocker.py runs and produces expected output
- [x] functional.sh: recommendations are sensible
- [x] e2e.sh: JSON output and multiple fixtures work

## Portable Run
```bash
# From repo root
python3 cka/cluster-admin/15-pdb-scale-blocker/tests/test_pdb_scale_blocker.py -v
bash cka/cluster-admin/15-pdb-scale-blocker/tests/integration.sh
bash cka/cluster-admin/15-pdb-scale-blocker/tests/functional.sh
bash cka/cluster-admin/15-pdb-scale-blocker/tests/e2e.sh

# Or via make
make offline
```

## References
- Cluster Autoscaler PDB handling: https://github.com/kubernetes/autoscaler/blob/master/cluster-autoscaler/FAQ.md#what-types-of-pods-can-prevent-ca-from-removing-a-node
- PDB API: https://kubernetes.io/docs/concepts/workloads/pods/disruptions/
