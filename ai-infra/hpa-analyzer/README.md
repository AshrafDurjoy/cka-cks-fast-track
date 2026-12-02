# HPA Scaling Lag Analyzer (B102)

Analyzes Horizontal Pod Autoscalers for scaling lag and cold start impact.

## Why HPA Is "Always Late"

HPA reacts to metrics after they change. The delay includes:

| Component | Time |
|-----------|------|
| HPA sync period | ~15 seconds |
| Stabilization window | 0-300 seconds |
| Pod scheduling | ~1-5 seconds |
| Pod start (CPU) | ~5-30 seconds |
| Pod start (GPU) | ~3-10 minutes |

**Total: 90-150 seconds is normal** for CPU pods. GPU pods can be 5+ minutes.

## What It Checks

| Check | Description |
|-------|-------------|
| Scaling lag estimate | Time from metric change to pod ready |
| CPU-only metric | Flags lagging indicator for spiky traffic |
| No behavior config | Using slow defaults |
| Fixed replicas | min >= max (no scaling) |
| Cold start impact | GPU and init container overhead |

## Usage

```bash
# Analyze HPA YAML
python3 hpa_analyzer.py hpa.yaml

# From kubectl
kubectl get hpa -A -o yaml > hpas.yaml
python3 hpa_analyzer.py hpas.yaml

# JSON output
python3 hpa_analyzer.py --json hpa.yaml
```

## Example Output

```
prod/default-hpa -> Deployment/api
  Replicas: 2 (min: 1, max: 10)
  Scale-up lag: ~20s
  Scale-down lag: ~320s

Issues:
  [INFO] prod/default-hpa
    CPU-only metric is a lagging indicator for traffic spikes
    -> Consider adding queue depth or request rate metrics with KEDA for spiky traffic

  [INFO] prod/default-hpa
    No scaling behavior configured (using defaults)
    -> Configure behavior.scaleUp for faster response to traffic spikes
```

## Reducing Scaling Lag

### 1. Tune HPA Behavior
```yaml
behavior:
  scaleUp:
    stabilizationWindowSeconds: 0  # Immediate scale-up
    policies:
    - type: Percent
      value: 100
      periodSeconds: 15
```

### 2. Use Queue Depth with KEDA
CPU is a lagging indicator. For spiky traffic, scale on queue depth:
```yaml
# KEDA ScaledObject
triggers:
- type: rabbitmq
  metadata:
    queueName: tasks
    queueLength: "10"
```

### 3. Pre-warm Capacity
- Increase minReplicas for warm capacity
- Use predictive scaling (KEDA cron trigger)
- Pre-pull images with DaemonSet

### 4. Reduce Pod Start Time
- Smaller images
- Pre-pulled images
- Remove init containers where possible
- For GPU: warm pool with low-priority placeholder pods

## Tests

```bash
# Unit tests (16)
python3 tests/test_hpa_analyzer.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline analyzer only.** Does not measure actual scaling events.
