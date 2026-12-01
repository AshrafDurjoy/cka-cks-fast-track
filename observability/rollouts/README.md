# Canary with automatic rollback (Argo Rollouts)

Status: not run. Plan day 19. Roadmap M10.

## What it shows

A new version gets 25% of pods, then 50%, then 100%. After each step, an AnalysisTemplate asks Prometheus for the 5xx ratio. If it is 1% or more twice, the rollout aborts and the stable version takes all traffic again, with nobody typing a command.

## Run it (EKS or kind, with ingress-nginx, kube-prometheus-stack and Argo Rollouts installed)

```bash
# Argo Rollouts: pin a release from its releases page (not checked)
kubectl create namespace argo-rollouts
kubectl -n argo-rollouts apply -f https://github.com/argoproj/argo-rollouts/releases/download/<version>/install.yaml
kubectl argo rollouts version                     # plugin, from the same release page

kubectl -n demo-web apply -f observability/rollouts/analysis-error-ratio.yaml
kubectl -n demo-web apply -f observability/rollouts/demo-web-rollout.yaml
kubectl argo rollouts get rollout web -n demo-web --watch

# good release: promotes through every step
kubectl argo rollouts set image web web=nginx:1.27.4 -n demo-web
# bad release: point a test route at a path that returns 500, or ship an image that fails readiness,
# then watch: Degraded, then aborted, stable back at 100%
```

## Explain it

| Field | Job |
| --- | --- |
| `kind: Rollout` | Replaces a Deployment; same pod template, extra strategy |
| `canary.steps` | Ordered plan: weight, pause, analysis |
| `setWeight` | Share of the new version. Without a traffic router it is the share of pods |
| `pause.duration` | Time for metrics to build up before judging |
| `analysis.templates` | Which checks gate the next step |
| `successCondition: result[0] < 0.01` | Pass while errors stay under 1% |
| `failureLimit: 1` | One bad reading is tolerated, the second aborts |
| `count`, `interval` | 4 readings, 30 seconds apart |

Interview points: a canary limits blast radius; the analysis makes rollback automatic and fast; the metric must be the same one the SLO uses, or you will promote releases that burn budget.

## Cloud Foundation tie-back

Same idea as CodeDeploy canary or linear deployments with CloudWatch alarms as the rollback trigger, or a phased landing-zone change rolled to one OU before all of them, with a health signal deciding whether to continue.

## Sources

- `argoproj/argo-rollouts` docs and examples (canary steps, AnalysisTemplate with Prometheus), per `docs/enterprise-patterns.md`: not opened this cycle, not checked.
