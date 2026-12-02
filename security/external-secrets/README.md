# External Secrets Operator Checker (B98)

Offline linter for ExternalSecret and SecretStore manifests. Checks configuration
hygiene before deploying to a cluster.

## What It Checks

### ExternalSecret
| Field | Check | Severity |
|-------|-------|----------|
| refreshInterval | Present and not too long (>24h) | warning |
| secretStoreRef | Present with valid kind | error |
| target | Present | error |
| target.creationPolicy | Not Orphan | warning |
| target.deletionPolicy | Not Retain (unless intentional) | info |
| data/dataFrom | At least one present | error |

### SecretStore / ClusterSecretStore
| Field | Check | Severity |
|-------|-------|----------|
| provider | Present | error |

## Usage

```bash
# Check a single file
python3 eso_check.py manifests/external-secret.yaml

# Check multiple files
python3 eso_check.py manifests/*.yaml

# Exit codes
# 0 = no errors (warnings OK)
# 1 = one or more errors
```

## Example Output

```
manifests/broken-es.yaml:
  [WARN] refreshInterval: Missing refreshInterval
         -> Set refreshInterval (e.g., 1h) so secrets sync on rotation
  [ERROR] secretStoreRef: Missing secretStoreRef
         -> Reference a SecretStore or ClusterSecretStore

manifests/good-es.yaml: OK

Summary: 1 errors, 1 warnings, 0 info
```

## Why refreshInterval Matters

External secrets managers (Vault, AWS Secrets Manager, Azure Key Vault) rotate
credentials on a schedule. If the ESO refreshInterval is too long or missing,
Kubernetes Secrets go stale and pods using them fail auth.

Recommended: 1h for most cases, 15m for high-rotation credentials.

## Tests

```bash
# Unit tests (19)
python3 tests/test_eso_check.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## CKS Exam Relevance

The CKS exam covers:
- Secret management best practices
- External secret stores (Vault, cloud providers)
- Pod security and credential lifecycle

This checker helps validate that ExternalSecret manifests follow these practices.

## Status

**Offline checker only.** Does not connect to clusters or validate SecretStore
backends. For cluster validation, run:

```bash
kubectl get externalsecret -A -o json | jq '.items[] | select(.status.conditions[].status != "True")'
```
