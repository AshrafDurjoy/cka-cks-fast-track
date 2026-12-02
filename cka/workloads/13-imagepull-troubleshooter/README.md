# ImagePull Troubleshooter (B111)

Diagnoses container image pull failures (ImagePullBackOff, ErrImagePull).

## Common Causes

| Issue | Description |
|-------|-------------|
| Wrong tag | Tag doesn't exist in registry |
| Auth required | Private registry needs credentials |
| Rate limited | Docker Hub pull limit exceeded |
| Not found | Repository doesn't exist |
| Network error | Can't reach registry |

## Usage

```bash
# Analyze error message
python3 imagepull_analyzer.py --image nginx:wrong --error "manifest not found"

# Parse image reference
python3 imagepull_analyzer.py --parse gcr.io/my-project/app:v1

# JSON output
python3 imagepull_analyzer.py --json --image myapp:v1 --error "unauthorized"
```

## ImagePullBackOff vs ErrImagePull

- **ErrImagePull**: First pull attempt failed
- **ImagePullBackOff**: Retrying with exponential backoff (10s, 20s, 40s... up to 5m)

Both mean the same thing: image pull failed.

## Common Fixes

### Wrong Tag
```bash
# Check if tag exists
docker pull nginx:nonexistent  # Will fail

# Use a valid tag
image: nginx:1.25
# or
image: nginx:latest
```

### Private Registry Auth
```bash
# Create secret
kubectl create secret docker-registry regcred \
  --docker-server=gcr.io \
  --docker-username=_json_key \
  --docker-password="$(cat key.json)"

# Add to pod
spec:
  imagePullSecrets:
  - name: regcred
```

### Docker Hub Rate Limit
```
Anonymous: 100 pulls / 6 hours
Authenticated: 200 pulls / 6 hours
```

Fix:
```bash
# Authenticate to Docker Hub
kubectl create secret docker-registry dockerhub \
  --docker-server=docker.io \
  --docker-username=<user> \
  --docker-password=<token>

# Or use a registry mirror
```

### Image Not Found
```bash
# Check image name spelling
# Check repository exists
# Check you have access
```

## Debugging Commands

```bash
# Check pod events
kubectl describe pod <name> | grep -A10 Events

# Check image pull events
kubectl get events -n <ns> | grep Pull

# Test pull manually
docker pull <image>
```

## Image Reference Format

```
[registry/]repository[:tag][@digest]

Examples:
nginx                       -> docker.io/library/nginx:latest
nginx:1.25                  -> docker.io/library/nginx:1.25
myuser/app                  -> docker.io/myuser/app:latest
gcr.io/project/app:v1       -> gcr.io/project/app:v1
nginx@sha256:abc...         -> docker.io/library/nginx@sha256:abc...
```

## CKA Exam Relevance

ImagePull troubleshooting is core CKA:
- Understanding image references
- imagePullSecrets configuration
- Debugging pull failures
- Registry authentication

## Tests

```bash
# Unit tests (15)
python3 tests/test_imagepull_analyzer.py -v

# Shell tests (3)
bash tests/integration.sh
bash tests/functional.sh
bash tests/e2e.sh
```

## Status

**Offline analyzer only.** Analyzes error messages, does not connect to cluster.
