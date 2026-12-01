# Acceptance and test map: B84 etcd space alarm recovery

Status: unit, integration and performance run on the build laptop. The functional test reads a real etcd in the kubeadm lab and needs the lab up. The tool prints commands and never runs them, and no recovery was done on any etcd.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Parsing, states, fragmentation, plan order, notes, endpoint check, report (25) | `python3 cka/cluster-admin/12-etcd-nospace/tests/test_etcd_space.py` | Build laptop | Pass |
| Integration | Five fixtures through the command line, exit codes, corrupt gets no defrag, bad input refused | `cka/cluster-admin/12-etcd-nospace/tests/integration.sh` | Build laptop | Pass |
| Functional | Real `etcdctl endpoint status` and `alarm list` from the kubeadm lab; fresh lab reads OK; a 1 MiB quota would read NOSPACE | `cka/cluster-admin/12-etcd-nospace/tests/functional.sh` | M1 (kubeadm lab) | Not run |
| End to end | Integration, then functional | `cka/cluster-admin/12-etcd-nospace/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 1,000 clusters assessed and planned in under 1 s (fake data) | `test_etcd_space.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | three members at 2 GiB and a NOSPACE alarm | you run the tool | state NOSPACE and eight steps: compact, defrag follower, check, defrag follower, check, defrag leader, disarm, final check | `python3 cka/cluster-admin/12-etcd-nospace/etcd_space.py --alarms cka/cluster-admin/12-etcd-nospace/fake/alarms.txt < cka/cluster-admin/12-etcd-nospace/fake/status-nospace.json` |
| 2 | live data at 1.9 GiB of a 2 GiB quota | you run the tool | it says defrag will not free enough | `... < fake/status-inuse-full.json` |
| 3 | a CORRUPT alarm | you run the tool | no compact or defrag step, a note to restore from a snapshot | `... --alarms fake/alarms-corrupt.txt < fake/status-nospace.json` |
| 4 | an interviewer asks "no new pods can be created and kubectl says database space exceeded, what is wrong?" | you answer in 3 minutes | etcd hit its backend quota (`--quota-backend-bytes`, default 2GB) and raised NOSPACE; check `endpoint status` (dbSize vs dbSizeInUse), compact, defrag one member at a time, disarm; then find what grew | spoken |
| 5 | an interviewer asks "why is the alarm not about disk space?" | you answer in 1 minute | it is about etcd's own quota; free host disk does not help, and a full host disk can break WAL or snapshot writes first | spoken |

Checked against the etcd blog (etcd.io, opened): the JSON shape of `endpoint status`, `dbSize` minus `dbSizeInUse` as the reclaimable space, the quota flag, 2GB default and 8GB suggested maximum, the error message and the NOSPACE alarm in the status table.

Not checked: the default being exactly 2 GiB, the plain text of `etcdctl alarm list`, the static pod name in the functional script, the v3.5.0 to 3.5.5 advice (one vendor article, snippet), and that compacting to the latest revision is enough before defrag.
