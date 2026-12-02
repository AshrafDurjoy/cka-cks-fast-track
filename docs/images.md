# Pinned images and arm64 (M1) status

Status: not run. Every "arm64" cell is "not checked" until `tools/check-arm64.sh --repo` runs on the M1 with Colima. After each lab install, also run `tools/check-arm64.sh --cluster` to cover images that Helm charts pull (kube-prometheus-stack, Argo CD, Kueue, KEDA, ingress controllers).

Regenerate the list: `tools/check-arm64.sh --list`.

| Image | Used in | arm64 | Note (from memory, not checked) |
| --- | --- | --- | --- |
| aquasec/kube-bench:v0.15.6 | cks/cluster-setup 03, 04 | not checked | |
| busybox:1.36.1 | most CKA scenarios, kueue job | not checked | Multi-arch on Docker Hub |
| curlimages/curl:8.11.1 | cka/networking | not checked | |
| registry.k8s.io/pause:3.10 | ai-infra/predictive-scaling (warm pool) | not checked | Multi-arch expected, not checked |
| gcr.io/distroless/static-debian12:nonroot | cks/supply-chain | not checked | Tag moves: pin by digest in the lesson |
| ghcr.io/ggml-org/llama.cpp:server-b6000 | ai-infra/llamacpp | not checked | Confirm the CPU server tag has arm64 |
| golang:1.24.4 | cks/supply-chain | not checked | |
| hashicorp/http-echo:1.0.0 | cka/networking | not checked | |
| kindest/node:v1.37.0 | labs/versions.env | not checked | Tag existence not checked; kind publishes multi-arch node images |
| kubesec/kubesec:v2.14.2 | cks/supply-chain | not checked | Possible amd64 only: run the binary instead if so |
| nginx:1.27.3 | most scenarios | not checked | |
| nginxinc/nginx-unprivileged:1.27.3 | security/pod-security | not checked | |
| ollama/ollama:0.5.4 | ai-infra/stage1-ollama | not checked | Was latest; pinned in B24, version not checked |
| registry:2.8.3 | cks/supply-chain | not checked | |
| registry.k8s.io/coredns/coredns:v1.11.3 | cka/networking/11 | not checked | |
| registry.k8s.io/e2e-test-images/jessie-dnsutils:1.3 | cka/networking/11 | not checked | Suspect amd64 only: fall back to busybox nslookup |
| quay.io/iovisor/bpftrace:v0.21.2 | linux/deep/04 | not checked | Tag and arm64 build not checked |
| nicolaka/netshoot:v0.13 | linux/, linux/deep/03 | not checked | Used with kubectl debug, missed by the YAML scan |
| localstack/localstack:4.0.3 | ai-infra/training | not checked | Tag and arm64 build not checked |
| python:3.12.8-slim | ai-infra/training | not checked | Official image, multi-arch expected |
| rayproject/ray:2.40.0-aarch64 | ai-infra/ray | not checked | aarch64 tag naming not checked |
| ghcr.io/mlflow/mlflow:v2.19.0 | ai-infra/mlops | not checked | Tag and arm64 build not checked |
| vllm/vllm-openai:v0.6.4 | gpu/session-1 | not checked | Runs on a paid amd64 GPU node, not the M1 |
| otel/opentelemetry-collector-contrib:0.115.1 | observability/otel | not checked | Tag and arm64 build not checked |
| ghcr.io/k8snetworkplumbingwg/multus-cni:v4.1.4-thick | gpu/networking (via the pinned daemonset manifest) | not checked | Tag and arm64 build not checked |

## What to do with a "no"

1. Look for a multi-arch tag of the same version.
2. If none, swap to an equivalent image (for example busybox for DNS tools), update the lesson, and re-run its verify.sh.
3. As a last resort, run it under emulation: `colima start --arch x86_64` (slow; not checked).
