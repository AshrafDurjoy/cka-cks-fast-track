# Kubeflow Trainer v2: TrainJob, runtimes and the initializer deadlock

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: the checker always; the kind lab if the Trainer and PyTorch images have arm64 builds (not checked). The Trainer SDK can also run TrainJobs locally without a cluster (local process, Docker or Podman backends). Namespace: `trainer-lab`.

## Why

Kubeflow graduated in CNCF in 2026 and Trainer v2 (TrainJob plus Training Runtimes) is its training API. Lab and platform ads ask for distributed training on Kubernetes; the classic failure is a job that half starts and hangs.

## Steps

1. **Read the job.** `trainjob.yaml`: the torch-distributed runtime, 2 nodes, CPU resources, a dataset initializer, and the Kueue queue label.
2. **Check before submitting.** `python3 check_trainjob.py trainjob.yaml quota.yaml`. Remove the queue label and run it again to see the deadlock risk.
3. **Install.** `TRAINER_VERSION=<pinned> KUEUE_VERSION=<pinned> ./install.sh`.
4. **See it held, then run.** `tests/e2e.sh` applies the quota, the queues (`kueue.yaml`) and the code, then `verify.sh` shows the job held as a whole and completing after the quota is raised.
5. **Python path.** With the SDK: `TrainerClient().train(trainer=CustomTrainer(func=..., num_nodes=2, resources_per_node={"cpu": 1, "memory": "2Gi"}))`, or the local backend on the M1 with no cluster.
6. **Explain it.** Acceptance item 4 out loud.

## Cloud Foundation tie-back

Same as service quotas in a landing zone: a deployment that needs several resources must check the whole set fits before it starts, or it fails half-built and holds what it took. Pre-flight checks and all-or-nothing admission prevent it.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- Kubeflow Trainer getting-started page (kubeflow.org, opened in sweep 64): torch-distributed runtime, SDK `CustomTrainer` with `num_nodes` and `resources_per_node`, scheduler integrations, local execution backends.
- CNCF Kubeflow graduation and Trainer v2.4 workload-aware scheduling with the initializer deadlock example (snippets, sweep 63).
- TrainJob YAML field names, install paths and condition names: from memory, not checked.
