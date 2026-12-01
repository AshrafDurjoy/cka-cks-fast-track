# Slurm basics: queue and run a 2-node job (backlog B33)

Lab: Docker Compose on Colima, on the M1. Free. The image is built locally from Ubuntu, so it is arm64 native.
Status: not run. `tests/test_slurm.py` passes here; the containers were not built or started. Slurm option names and Ubuntu package names are from memory, not checked.

## Scenario

HPC and research teams (Jump Trading's HPC ad names Slurm, `docs/employers.md`) submit batch jobs with `sbatch`. Stand up a small Slurm cluster, submit a 2-node job, read the queue, and explain how Slurm maps to Kubernetes, Kueue and Ray.

## Solution

```bash
python3 ai-infra/slurm/tests/test_slurm.py
docker compose -f ai-infra/slurm/compose.yaml up -d --build
docker compose -f ai-infra/slurm/compose.yaml exec slurmctld sinfo          # debug partition, c[1-2] idle
docker compose -f ai-infra/slurm/compose.yaml cp ai-infra/slurm/job.sbatch slurmctld:/shared/job.sbatch
docker compose -f ai-infra/slurm/compose.yaml exec slurmctld sbatch /shared/job.sbatch
docker compose -f ai-infra/slurm/compose.yaml exec slurmctld squeue
docker compose -f ai-infra/slurm/compose.yaml exec slurmctld sh -c 'cat /shared/hello-*.out'   # sum of ranks: 1
docker compose -f ai-infra/slurm/compose.yaml down -v
```

If a node shows `down`, run `scontrol update nodename=c1 state=resume` and read `/var/log/slurm/slurmd.log`.

## Explanation

| Slurm | Meaning | Kubernetes nearest |
| --- | --- | --- |
| slurmctld | Central controller and scheduler | API server plus scheduler |
| slurmd | Agent on each compute node | kubelet |
| munge | Shared-key auth between daemons | Node credentials, TLS |
| Partition | A queue over a set of nodes with limits | Node pool plus a Kueue ClusterQueue |
| `sbatch` / `srun` / `squeue` / `scancel` | Submit, launch tasks, list, cancel | `kubectl apply`, exec, get, delete |
| `--nodes=2 --ntasks-per-node=1` | Gang allocation: the job starts only when both nodes are free | Kueue all-or-nothing, JobSet |
| GRES `gpu:8` | Generic resources such as GPUs, per node | `nvidia.com/gpu` extended resource |
| Fair share (multifactor priority plus slurmdbd) | Priority falls for accounts that used more than their share | Kueue cohorts and fair sharing |
| Backfill | Small jobs run in gaps that do not delay the next big job | Kueue does not backfill the same way (not checked) |

| Choose | When |
| --- | --- |
| Slurm | Bare-metal HPC, researchers who know `sbatch`, mature gang scheduling and accounting |
| Kubernetes plus Kueue | One platform for services and batch, cloud nodes, GitOps, quotas per team |
| Ray | Python-first distributed apps; runs on top of either |
| Slinky or Soperator (Slurm on Kubernetes) | Teams want `sbatch` but the platform is Kubernetes (projects not checked) |

## Break it and redo

1. Submit 3 copies of the job at once: two wait (`PD` with reason `Resources`), because each needs both nodes.
2. Add a second partition `short` with `MaxTime=1` and submit a job asking for 5 minutes: read the rejection.
3. Stop `c2` (`docker compose stop c2`) during a job and watch the node go `down` and the job fail or requeue.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

AWS ParallelCluster is Slurm on EC2, built from a config file like the account and network modules you already write. Knowing the Slurm side lets you talk to HPC users in their terms while the platform stays code.

## Sources

- Slurm documentation (slurm.conf, sbatch, quick start admin guide, GRES, fair share): not opened this cycle, not checked.
- `docs/employers.md` (read in an earlier turn).
