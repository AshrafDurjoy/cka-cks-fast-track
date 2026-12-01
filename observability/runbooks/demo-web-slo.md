# Runbook: demo-web error budget burn

Status: not run.

**What it means:** demo-web is returning 5xx to users faster than the SLO allows. Fast burn pages; slow burn is a ticket for the same day.

**First checks (5 minutes):**
1. Did a release just happen? `kubectl argo rollouts get rollout web -n demo-web` or `kubectl -n argocd get application demo-web`, and `git log -5 -- gitops/workloads/demo-web`.
2. Are pods healthy? `kubectl -n demo-web get pods`, then `observability/runbooks/pod-restarting.md` if they restart.
3. Is it the app or the edge? Compare ingress 5xx with the pods' own logs: `kubectl -n demo-web logs deploy/web --tail=50`.

**Fixes:**
- Recent release: roll back by Git (`git revert`, see `gitops/01-sync-and-rollback`), or `kubectl argo rollouts abort web -n demo-web` during a canary.
- Capacity: scale out, check HPA (`cka/workloads/04-hpa`).
- Dependency down: fail fast or serve a static page; escalate to its owner.

**Escalate:** fast burn not improving 15 minutes after the first action.

**After:** incident write-up from `observability/templates/incident.md`, with the budget spent.
