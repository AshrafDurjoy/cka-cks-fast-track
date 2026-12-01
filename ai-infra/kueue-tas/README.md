# Kueue Topology-Aware Scheduling and MultiKueue

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: yes (kind with fake block and rack labels; the MultiKueue step needs a second kind cluster and about 8 GB). Namespace: `kueue-tas`.

## Why

Big training jobs run fastest when their ranks sit close together, because every step waits for the slowest link (`tools/python/allreduce.py`). Kueue's TAS places a job by rack and block; MultiKueue sends jobs to whichever cluster has room. Lab and neocloud ads ask for exactly this scheduler work.

## Steps

1. **Read the topology.** `kind-config.yaml` labels 4 workers into blocks b1 and b2 and racks r1 to r4. `topology.yaml` defines the Topology (block, rack, host), a TAS ResourceFlavor that names it, and TAS-only queues.
2. **Read the asks.** `jobs.yaml`: `rack-required` must fit one rack; `block-preferred` should fit one block and may spread.
3. **Run it.** `KUEUE_VERSION=<pinned> tests/e2e.sh` creates the cluster, installs Kueue, applies everything and runs `verify.sh`.
4. **Check placement.** `verify.sh` exports real pods and node labels and runs `placement.py`: an error if the required rack is broken, a note if the preferred block is.
5. **Go multi-cluster.** `MULTIKUEUE=1 tests/e2e.sh` adds a worker cluster, a kubeconfig Secret, and the manager objects in `multikueue/`; a Job queued on the manager runs on the worker.
6. **Explain it.** Acceptance item 4 out loud.

## Cloud Foundation tie-back

Same as placement groups and AZ choice for low-latency EC2 fleets, and as account vending that spreads workloads across accounts when one hits its quota: place close for speed, spread across for capacity.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- Kueue TAS concepts page (kueue.sigs.k8s.io, opened in sweep cycle 50): Topology plus ResourceFlavor topologyName, the preferred annotation and its fallback, TAS-only ClusterQueues, Provisioning AdmissionCheck.
- Kueue TAS beta default and MultiKueue manager and worker roles (snippets, sweep 32).
- Topology apiVersion and levels field, the required annotation, MultiKueue object fields, kind node labels and the Kueue release URL: from memory, not checked.
