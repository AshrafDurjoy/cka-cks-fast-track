# ResourceQuota and LimitRange Compliance Checker (B100)

Validates namespace resource governance for cost and reliability.

## What It Checks

### LimitRange
| Check | Severity |
|-------|----------|
| No limits defined | error |
| Missing default/defaultRequest | warning |
| min exceeds default | error |
| default exceeds max | error |

### ResourceQuota
| Check | Severity |
|-------|----------|
| No hard limits defined | error |
| Usage > 100% (exceeded) | error |
| Usage > 80% (high) | warning |

### Alignment
| Check | Severity |
|-------|----------|
| Quota without LimitRange | warning |

### Pod Compliance
| Check | Severity |
|-------|----------|
| Exceeds LimitRange max | error |
| Below LimitRange min | error |
| Limit/request ratio exceeded | error |
| No resources, no defaults | warning |

## Usage

```bash
# Check YAML files
python3 quota_compliance.py namespace-config.yaml

# Check from kubectl output
kubectl get limitrange,resourcequota -A -o yaml > resources.yaml
python3 quota_compliance.py resources.yaml

# JSON output for scripting
python3 quota_compliance.py --json namespace.yaml
```

## Example Output

```
Total findings: 3
Errors: 0
Warnings: 3

[WARNING] prod/ResourceQuota/almost-full
  requests.cpu: High usage: 9 of 10 (90%)
  -> Consider increasing quota or reviewing workloads (at 90%)

[WARNING] prod/LimitRange/bad-limits
  limits[type=Container].default: No default or defaultRequest for Container
  -> Set default and defaultRequest to prevent pods without resources from being rejected
```

## Why This Matters

1. **Cost**: Without quotas, teams consume unbounded resources
2. **Stability**: Without limits, one workload can starve others
3. **Admission**: Without LimitRange defaults, pods without resources are rejected

## Best Practice Checklist

- [ ] Every namespace has a ResourceQuota
- [ ] Every namespace has a LimitRange with defaults
- [ ] LimitRange deployed before ResourceQuota
- [ ] min <= defaultRequest <= default <= max
- [ ] Usage monitored at 80% threshold
- [ ] maxLimitRequestRatio set to prevent overcommit abuse

## Tests

```bash
# Unit tests (21)
python3 tests/test_quota_compliance.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline checker only.** For live cluster analysis:

```bash
kubectl get limitrange,resourcequota -A -o yaml | python3 quota_compliance.py
```
