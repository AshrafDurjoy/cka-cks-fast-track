# Go taster: kgpu, a small Kubernetes CLI

Status: not run. Plan day 26. Roadmap M16 (taster) and M28 (controller, Phase 2). Go is in 8 of the 20 counted ads, none of them enterprise; Together AI and the labs ask for it.

## Scenario

Write a tool the GPU platform team would actually use: list each GPU node with allocatable, requested and free GPUs, and the GPU pods still waiting for a node. Keep the logic in pure functions with tests, and the Kubernetes calls thin.

## Solution

```bash
cd tools/go/kgpu
go mod tidy            # fetches client-go; versions in go.mod are not checked
go test ./...          # summary_test.go, written before summary.go
go run . --context kind-cka
```

On kind there are no GPUs, so the report says so. Pair it with `cka/troubleshooting/15-gpu-node-pinning` and a fake extended resource to see rows (variant 2 below).

## Explanation

| File | What it teaches |
| --- | --- |
| `summary.go` | Plain structs and pure functions: easy to test, no cluster needed. Sorting with `sort.Slice` |
| `summary_test.go` | Table-style tests with `reflect.DeepEqual`; one test per behaviour, including the awkward one (over-commit shows as negative free) |
| `main.go` | client-go: load kubeconfig with an explicit context, list nodes and pods with a timeout context, read `resource.Quantity` values, print with `tabwriter` |
| `go.mod` | Module path and dependency versions; `go.sum` pins exact hashes after `go mod tidy` |

Go ideas to explain out loud: errors are values you check (`if err != nil`), `context` carries timeouts and cancellation through every API call, maps of zero values (`used[n.Name]` is 0 if missing), and slices versus arrays.

## Break it and redo

1. Delete `summary.go`, keep the test, rebuild it against a stopwatch until `go test` passes.
2. Fake a GPU on kind: patch a node's status with an extended resource (`kubectl proxy` plus a JSON patch to `/api/v1/nodes/<node>/status`, adding `nvidia.com/gpu: "2"` to capacity; method not checked), run a pod that requests one, and check the report.
3. Add a `--namespace` filter and a test for it first.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the same shape as the small Python or Go tools you would write against cloud APIs for a landing zone: a thin API layer, a pure, tested core, and output a human can act on. In Phase 2 it grows into a controller that reclaims idle GPUs (roadmap M28), the Kubernetes version of a scheduled clean-up of untagged or idle resources.

## Sources

- `kubernetes/client-go` examples (out-of-cluster client configuration) and the Go standard library docs: not opened this cycle, not checked.
