# Graceful shutdown and connection draining

Lint Deployments and StatefulSets for graceful shutdown issues that cause 502 errors during rolling updates.

## Files

| File | Purpose |
| --- | --- |
| shutdown_check.py | Checker: preStop, grace period, readinessProbe, minReadySeconds |
| tests/test_shutdown_check.py | 20 unit tests |
| tests/integration.sh | Runs the checker on fixtures |
| tests/functional.sh | Validates recommendations |
| tests/e2e.sh | Runs on both fixtures |
| tests/fixtures/ | Broken and good deployments |
| acceptance.md | Acceptance checklist |

## Run

```bash
python3 shutdown_check.py deployment.yaml         # Check a file
python3 tests/test_shutdown_check.py              # Unit tests
bash tests/integration.sh                         # Integration test
bash tests/functional.sh                          # Functional test
bash tests/e2e.sh                                 # E2E test
```

## What it checks

| Check | Why |
| --- | --- |
| preStop hook present | Without it, app receives SIGTERM while endpoints still route traffic |
| preStop sleep 5-15s | Lets endpoints, service mesh and load balancer converge |
| terminationGracePeriodSeconds | Must exceed preStop + app drain time or SIGKILL kills in-flight work |
| readinessProbe | Endpoints are removed when probe fails, stopping new traffic |
| minReadySeconds | Rolling update waits for new pods to be ready before terminating old ones |

## The problem

A rolling update removes the old pod from endpoints and sends SIGTERM. Without a preStop sleep:

1. kubelet sends SIGTERM immediately
2. Endpoints controller and load balancer are still sending traffic
3. App closes listener while requests are in flight
4. Users see 502 errors

## The fix

```yaml
spec:
  minReadySeconds: 5
  template:
    spec:
      terminationGracePeriodSeconds: 60
      containers:
        - name: app
          readinessProbe:
            httpGet:
              path: /healthz
              port: 8080
          lifecycle:
            preStop:
              exec:
                command: ["sh", "-c", "sleep 10 && /app/shutdown"]
```

The preStop sleep gives endpoints and load balancers time to stop routing to the pod before SIGTERM reaches the app.

## Sources

Findings from 3-hour loop cycle 2 (snippets, pages not opened):

- preStop sleep 5-15s lets data plane converge before SIGTERM
- Default grace period is 30s
- Without preStop, traffic routes to terminating pods for several seconds
- Connection draining needs preStop, app signal handler, and minReadySeconds coordination

Status: not run (needs cluster for real rolling update tests)
