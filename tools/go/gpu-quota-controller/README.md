# gpu-quota-controller: a Kubernetes controller in Go (roadmap M28)

Lab: kind-cka on the M1 with fake GPUs (`gpu/fake/01-fake-gpu-node`). Free. Namespace `tools-gq-01`.
Status: not run. `quota/` is tested (`go test` passes); `main.go` and `api/` were not compiled here because controller-runtime could not be downloaded on this laptop. API names are from memory, not checked.

## Scenario

Teams must not hold more GPUs than their quota. Pods carry a scheduling gate, so the scheduler ignores them until something removes it. Write a controller that watches `TeamQuota` objects and pods labelled `team`, and removes the gate from the oldest waiting pods while they fit.

## Solution

```bash
cd tools/go/gpu-quota-controller
(cd quota && go test ./...)          # the decision logic, table tests
go mod tidy && go build ./...        # on the M1, fetches controller-runtime
gpu/fake/01-fake-gpu-node/setup.sh && gpu/fake/01-fake-gpu-node/solution.sh   # 4 fake GPUs
kubectl apply -f config/crd.yaml
go run . &                           # uses your kubeconfig
kubectl apply -f config/sample.yaml
kubectl get tq                       # team-a  Max 4  Used 4  Waiting 1  State Full
kubectl -n tools-gq-01 get pods      # train-1 and train-2 Running, train-3 SchedulingGated
kubectl -n tools-gq-01 delete pod train-1   # train-3 is admitted next
```

## Explanation

| Part | Job |
| --- | --- |
| `quota.Decide` | Pure function: used GPUs from running (and already ungated) pods, admit pending pods oldest first while they fit |
| `TeamQuota` CRD | Desired state (`spec.maxGPUs`) and observed state (`status`), cluster-scoped, named after the team |
| Reconcile loop | Level-triggered: read everything, compute, act, write status. Safe to run again at any time |
| Pod watch with a map function | A pod change wakes the TeamQuota for its team label |
| Scheduling gate | Holds a pod out of scheduling; only removal is allowed, which suits an admission controller |
| Status subresource | Status updates do not bump the spec generation |

Why the logic is separate: it is the part with rules, so it gets fast table tests without a cluster. envtest (a real API server binary in tests) is the next step for the wiring (not run).

Kueue does this properly (`gpu/kueue`); this controller is for learning the controller pattern.

## Break it and redo

1. Add a mutating webhook that adds the gate to every pod with a `team` label, so users cannot skip it.
2. Lower `maxGPUs` to 2 while 4 are running: status shows `OverQuota`, nothing is evicted. Decide whether it should evict, and write the test first.
3. Write an envtest test that creates a TeamQuota and two gated pods and waits for one gate to go.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

The same reconcile idea as account vending pipelines: desired state in a file, a loop that makes reality match, status reported back. Writing one by hand is what makes operators readable at work.

## Sources

- controller-runtime and kubebuilder book (reconcile, watches, status), Kubernetes docs "Pod Scheduling Readiness" (scheduling gates): not opened this cycle, not checked.
