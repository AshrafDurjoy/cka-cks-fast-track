# Training infrastructure basics: 2-pod DDP, checkpoints, resume (roadmap M29)

Lab: kind-cka on the M1, CPU only, free (LocalStack for S3). The paid 2-node GPU run is `gpu-2node-runsheet.md`. Namespace `ai-train-01`.
Status: not run. `checkpoint.py` and `s3_sync.py` are unit tested here; PyTorch, LocalStack and the cluster were not run.

## Scenario

Run a small PyTorch data-parallel job on 2 pods, checkpoint every 50 steps, kill a pod mid-run, and prove it resumes from the last complete checkpoint. Then copy checkpoints to S3 with the manifest last.

## Solution

```bash
python3 ai-infra/training/tests/test_checkpoint.py && python3 ai-infra/training/tests/test_s3_sync.py
kubectl apply -f ai-infra/training/job.yaml     # namespace, headless Service, StatefulSet (waits for the ConfigMap)
kubectl -n ai-train-01 create configmap train-code \
  --from-file=ai-infra/training/ddp_train.py --from-file=ai-infra/training/checkpoint.py \
  --from-file=ai-infra/training/s3_sync.py
kubectl -n ai-train-01 logs -f train-0          # loss falls, "step 50" ... 
kubectl -n ai-train-01 delete pod train-1       # mid-run: both ranks restart, rank 0 prints "resumed from step N"
kubectl apply -f ai-infra/training/localstack.yaml
kubectl -n ai-train-01 exec train-0 -- sh -c 'pip install -q boto3 && \
  S3_ENDPOINT=http://localstack:4566 AWS_ACCESS_KEY_ID=test AWS_SECRET_ACCESS_KEY=test AWS_DEFAULT_REGION=eu-west-2 \
  python3 -c "import boto3;boto3.client(\"s3\",endpoint_url=\"http://localstack:4566\").create_bucket(Bucket=\"ckpts\",CreateBucketConfiguration={\"LocationConstraint\":\"eu-west-2\"})" && \
  python3 /code/s3_sync.py --dir /ckpt --bucket ckpts --prefix run-1'
```

## Explanation

| Part | Job |
| --- | --- |
| StatefulSet plus headless Service | Stable names (`train-0.train`) so ranks find the rendezvous host |
| torchrun | Starts the process, sets rank and world size, handles rendezvous |
| gloo backend | Collectives on CPU; NCCL replaces it on GPUs (`nccl.md`) |
| Rank 0 saves | DDP keeps weights identical, so one copy is enough |
| Manifest last (`checkpoint.py`) | A crash mid-save leaves no manifest, so resume ignores that step |
| Resume | Rank 0 loads, DDP broadcasts weights to the others |
| `s3_sync.py` | Uploads only complete steps, manifest last, skips steps already there |

Why a pod kill restarts both ranks: a collective cannot finish with a rank missing, so the survivors time out and exit; the StatefulSet restarts them and they resume together. Elastic training (torchrun `--max-restarts`, elastic world size) is the next step (not checked).

## Break it and redo

1. Start with `--slow-rank 1` and watch step time on rank 0 grow: one straggler slows everyone (design 13).
2. Delete the newest `MANIFEST.json` in `/ckpt` and confirm resume picks the previous step.
3. Add a NetworkPolicy that blocks port 29500 and read the rendezvous error.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Same thinking as backup and restore drills for accounts: the copy only counts if a restore from it has been tested, and the write must be atomic so a half-finished backup is never trusted.

## Sources

- PyTorch docs: DDP, torchrun, distributed checkpointing; LocalStack S3 docs; boto3 S3 client docs: not opened this cycle, not checked. Design background: `design/05-checkpoint-storage.md`, `design/13-training-failure-detection.md`.
