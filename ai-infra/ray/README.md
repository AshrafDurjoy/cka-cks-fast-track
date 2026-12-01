# Ray on Kubernetes: KubeRay, Ray Serve, Ray Train (backlog B32)

Lab: kind-cka on the M1, CPU only, free. Namespace `ai-ray-01`. The GPU variant is paid (`docs/m1-free-path.md`).
Status: not run. Manifest tests pass here; Ray, the operator and the cluster were not run. The image tag `rayproject/ray:2.40.0-aarch64` and the operator chart version are not checked.

## Scenario

Your platform team is asked to support Ray, which 5 of 24 ads group with GPU serving and schedulers (`docs/research/ads.md`). Install the KubeRay operator, run a long-lived Ray cluster, serve a model that scales its replicas on queued requests, and run a training job on a cluster that exists only for that job.

## Solution

```bash
python3 ai-infra/ray/tests/test_manifests.py
helm repo add kuberay https://ray-project.github.io/kuberay-helm/
helm install kuberay-operator kuberay/kuberay-operator --version 1.2.2 -n ai-ray-01 --create-namespace
kubectl apply -f ai-infra/ray/raycluster.yaml
kubectl -n ai-ray-01 port-forward svc/ray-head-svc 8265 &     # Ray dashboard (service name not checked)

kubectl -n ai-ray-01 create configmap serve-app --from-file=ai-infra/ray/serve_app.py
kubectl apply -f ai-infra/ray/rayservice.yaml
kubectl -n ai-ray-01 port-forward svc/linear-serve-svc 8000 &  # name not checked
curl -X POST localhost:8000/ -d '{"x":[1,2,3]}'                 # {"y":[3.0,5.0,7.0]}

kubectl -n ai-ray-01 create configmap train-app --from-file=ai-infra/ray/train_job.py
kubectl apply -f ai-infra/ray/rayjob.yaml
kubectl -n ai-ray-01 get rayjob train-linear -w                 # SUCCEEDED, then the cluster is removed
```

## Explanation

| Object | Job |
| --- | --- |
| KubeRay operator | Turns Ray custom resources into head and worker pods and Services |
| RayCluster | Long-lived cluster; head runs the control store (GCS) and dashboard, workers run tasks |
| RayService | A Serve app plus its cluster; upgrades by starting a new cluster and switching traffic |
| `autoscaling_config` | Serve adds replicas when ongoing requests per replica pass the target |
| Ray autoscaler (`minReplicas`/`maxReplicas`) | Adds worker pods when tasks cannot be placed |
| RayJob | Cluster per job, deleted after `ttlSecondsAfterFinished` |
| Ray Train `TorchTrainer` | Starts workers, sets up DDP, stores checkpoints (compare `ai-infra/training`) |

| Need | Ray | Kueue | Slurm (B33) |
| --- | --- | --- | --- |
| Python-native distributed apps, serving and training in one framework | Strong | Not its job | Not its job |
| Team quotas and fair queueing of jobs | Weak alone; pair with Kueue | Strong | Strong |
| Gang scheduling large batch runs | Through Kueue or Volcano | Strong | Strong, mature |
| Who uses it | ML engineers | Platform teams | HPC and research |

## Break it and redo

1. Send 50 concurrent requests and watch Serve replicas rise in the dashboard, then fall.
2. Delete a worker pod during the RayJob and see whether training resumes from the last checkpoint.
3. Put the RayJob behind Kueue (`kueue.x-k8s.io/queue-name` label on the RayJob, support not checked) with the `gpu/kueue` quota.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Offering Ray as a platform is the same job as offering any managed runtime: an operator, quotas per team, a golden image, cost per team, and a clear line between what the platform owns (cluster lifecycle) and what users own (their code).

## Sources

- KubeRay docs (RayCluster, RayService, RayJob), Ray Serve autoscaling guide, Ray Train PyTorch guide: not opened this cycle, not checked.
- `docs/research/ads.md` (read in an earlier turn).
