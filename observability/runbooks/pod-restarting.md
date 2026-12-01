# Runbook: PodRestartingOften

Status: not run. Template for every runbook: what it means, first 3 checks, fixes, when to escalate.

**What it means:** a container restarted more than 3 times in 10 minutes. Users may see errors if all replicas are affected.

**First checks (5 minutes):**
1. `kubectl -n <ns> get pods` and `describe pod <pod>`: exit code in Last State (1 app error, 137 OOMKilled or killed, 143 SIGTERM).
2. `kubectl -n <ns> logs <pod> --previous`: the last lines before it died.
3. `kubectl -n <ns> rollout history deploy/<name>`: did a release just go out?

**Fixes:**
- Recent release: `kubectl rollout undo`.
- OOMKilled (137): raise the memory limit, then find the leak.
- Missing config or dependency: fix the ConfigMap, Secret or upstream, then restart.
- Liveness probe too strict: loosen it (see `cka/workloads/02-probes`).

**Escalate:** if every replica is down for more than 15 minutes, or the cause is outside the cluster.

**After:** write the incident note (`observability/` incident template, backlog B11).
