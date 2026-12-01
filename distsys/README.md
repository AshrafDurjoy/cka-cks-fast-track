# Distributed systems basics: Raft, quorum, failure modes

Status: not run. Plan day 25. Roadmap M15. Distributed systems appear in 11 of the 20 counted ads, and in nearly every lab and trading-firm infrastructure ad.

## Scenario

etcd, the database under every Kubernetes cluster, stays correct through crashes and network splits because it runs Raft. Learn Raft from a small working model: elect a leader, replicate writes, split the network, and see which writes survive.

## Solution (run it, then read it)

```bash
python3 -m unittest discover -s distsys/tests -t distsys -v
```

Play with it:

```python
import sys; sys.path.insert(0, "distsys")
from raft import Cluster
c = Cluster(5)
c.elect(0)                      # True: 0 is leader in term 1
c.append(0, "a")                # True: committed on all 5
c.partition({0, 1}, {2, 3, 4})
c.append(0, "b")                # False: 2 of 5 is not a majority
c.elect(2)                      # True: majority side elects 2 in term 2
c.append(2, "c")                # True: 3 of 5
c.heal(); c.replicate(2)
[n.log for n in c.nodes]        # every node: [(1,'a'), (2,'c')]; 'b' is gone
```

## Explanation

| Idea | In the model | Why it matters |
| --- | --- | --- |
| Term | `Node.term`, goes up with each election | A newer term always wins; an old leader steps down when it sees one |
| One vote per term | `Node.voted` | Prevents two leaders in the same term |
| Up-to-date check | `cand.last() < voter.last()` refuses the vote | A node that missed committed writes can never become leader, so committed data is never lost |
| Majority commit | `holders >= quorum(n)` | Any two majorities overlap in at least one node, which carries committed entries into every future term |
| Commit only current-term entries | the loop over `leader.log` checks the entry term | Stops an old-term entry being counted as safe too early (a known Raft subtlety) |
| Minority partition | `append` returns False | The minority side cannot accept writes; clients see errors, not silent divergence |

Simplifications compared with real Raft (so you know what you have not learned yet): no timers or randomised election timeouts, no persistent storage, log matching is "copy the leader's log" instead of per-entry consistency checks, no membership changes, no snapshots, no read leases.

### Quorum maths, and why etcd runs 3 or 5 members

| Members | Quorum | Can lose |
| --- | --- | --- |
| 1 | 1 | 0 |
| 3 | 2 | 1 |
| 4 | 3 | 1 |
| 5 | 3 | 2 |
| 7 | 4 | 3 |

An even number adds cost and latency but no extra failure tolerance. More members also make every write slower, because a majority must acknowledge it. Spread members across failure domains (zones), or a single zone outage takes the majority.

### Failure modes to name in interviews

| Failure | What happens |
| --- | --- |
| Leader crashes | Followers time out, a new election, a few seconds of no writes |
| Network partition | The majority side carries on; the minority side refuses writes |
| Slow disk on the leader | Heartbeats are late, elections flap; etcd is very sensitive to fsync latency |
| Lost quorum (2 of 3 gone) | No writes at all; the API server cannot change anything. Recovery is a snapshot restore (`cka/cluster-admin/01-etcd-backup-restore`) |
| Clock skew | Raft does not rely on clocks for safety; leases and certificates do |

## Break it and redo

1. Delete `raft.py`, keep the tests, and rebuild it from memory against a stopwatch.
2. Remove the up-to-date check and watch `test_stale_log_cannot_win` fail; explain the data loss it would cause.
3. Change the commit rule to count entries from any term and write a test that shows why that is unsafe (the old-term case).

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

You already design for this at account level: multi-AZ everything, an odd number of anything that votes, and a restore you have practised. On EKS AWS runs etcd for you, but the same reasoning decides how you spread node groups, set PodDisruptionBudgets, and choose between strong and eventual consistency in the data stores your platform offers.

## Sources

- Diego Ongaro and John Ousterhout, "In Search of an Understandable Consensus Algorithm" (the Raft paper), and the etcd documentation on cluster sizing and hardware: not opened this cycle, not checked. Add them to `docs/enterprise-patterns.md` after opening (proposed under the source rule).
