# Design 12: lifecycle and upgrades for 50 Kubernetes clusters

Status: not run. 40-minute spoken design. All numbers are invented assumptions for practice.

## Requirements

- 50 clusters (EKS) across dev, staging and prod; Kubernetes has about 3 minor releases a year and each is supported for about 14 months (not checked).
- Upgrade every cluster within 3 months of a release, with no customer impact.
- Out of scope: the apps' own release process (design 08).

## Numbers

| Item | Working |
| --- | --- |
| Upgrades a year | 50 x 3 = 150 control plane upgrades, plus node and add-on upgrades |
| Per upgrade effort, manual (assumed) | 1 day, so 150 days a year: must be automated |
| Nodes | 50 x 40 = 2,000 nodes rolled each time |

## Design

- Clusters as code: Terraform modules plus a cluster inventory file (version, tier, owner).
- Waves: dev clusters first, then staging, then prod in small batches with a bake time between waves.
- Pre-flight checks: deprecated API scan (kubent or pluto, not checked), add-on version matrix, PodDisruptionBudgets present, cluster health green.
- Control plane first, then managed add-ons, then node groups with surge (new nodes join, old ones drain respecting PDBs).
- Karpenter or managed node group drift replacement for AMI updates.
- Dashboard of version per cluster against the target; alert on clusters near end of support.

## Failure modes

| Failure | Effect | Answer |
| --- | --- | --- |
| Removed API still used | Deploys fail after upgrade | Scan manifests and live objects before the wave |
| Drain blocked by a bad PDB | Upgrade stuck | Report and time out, ask the owner, never force by default |
| Add-on incompatible | Networking or DNS breaks | Version matrix tested in dev; roll add-ons separately |
| Mass upgrade bug | Many clusters hit | Small waves, bake time, stop on the first red signal |

## Trade-offs

Many small clusters (blast radius small, more upgrades) versus few large ones; in-place upgrade versus blue-green clusters (cleaner, double cost during the switch).

## Spoken-review checklist

- [ ] Showed why automation is required, with numbers
- [ ] Waves with bake time and stop rules
- [ ] Deprecated API checks
- [ ] PDB-aware draining

## Cloud Foundation tie-back

Same shape as landing zone upgrades: non-prod first, staged promotion to prod, automated checks between stages.

## Sources

- EKS cluster upgrade best practices, Kubernetes version skew policy and deprecation guide: not opened this cycle, not checked. Lab version: `cka/cluster-admin/02-upgrade-control-plane`.
