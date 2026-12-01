# Acceptance and test map: B85 upgrade preflight

Status: unit, integration and performance run on the build laptop. The functional test copies the real static pod manifests from the kubeadm lab and needs it up. Nothing here ran on a real node, and the removed-API table was not compared with the Kubernetes guide.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Versions, removed APIs, target filtering, custom resources, static pod references, report (26) | `python3 cka/cluster-admin/13-upgrade-preflight/tests/test_preflight.py` | Build laptop | Pass |
| Integration | Fixtures at targets 1.25, 1.36 and 1.37, clean inputs, bad input refused | `cka/cluster-admin/13-upgrade-preflight/tests/integration.sh` | Build laptop | Pass |
| Functional | Real kubeadm static pods scan clean for 1.37; a planted Secret reference is caught | `cka/cluster-admin/13-upgrade-preflight/tests/functional.sh` | M1 (kubeadm lab) | Not run |
| End to end | Integration, then functional | `cka/cluster-admin/13-upgrade-preflight/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 3,000 manifest files scanned in under 15 s (about 4.6 s measured, 92% of it in file opens on this Mac) | `test_preflight.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a CronJob at `batch/v1beta1` and a PDB at `policy/v1beta1` | you scan for 1.37 | both reported with the version they were removed in (1.25) and the replacement | `python3 cka/cluster-admin/13-upgrade-preflight/preflight.py --manifests cka/cluster-admin/13-upgrade-preflight/fake/manifests --target 1.37` |
| 2 | an HPA at `autoscaling/v2beta2` | you scan for 1.25 | not reported (removed in 1.26); reported for 1.26 | same with `--target 1.25` |
| 3 | a static pod with a Secret volume | you scan for 1.37 | the Secret and the ConfigMap are reported, the hostPath volume is not | `... --static-pods .../fake/static-pods --target 1.37` |
| 4 | the same static pod | you scan for 1.36 | not checked, exit 0 | `... --target 1.36` |
| 5 | an interviewer asks "what do you check before a minor upgrade?" | you answer in 3 minutes | release notes for removals, deprecated API usage (manifests and live metrics), add-on and CRD compatibility, an etcd snapshot, static pod manifests, then one node at a time | spoken |

Not checked: the removed-API table (memory), the v1.37 static pod rule beyond Secrets and ConfigMaps (snippets), kube-dns deprecation and the SELinux change (snippets), and whether the scan of real kubeadm manifests is clean (functional test).
