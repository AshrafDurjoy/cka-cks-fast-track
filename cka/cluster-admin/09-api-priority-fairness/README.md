# 09: API Priority and Fairness, isolating a noisy client

Status: not run. Free on M1: yes (kind). Namespace: `cka-ca-09` (the APF objects are cluster scoped).

## Why

At large-cluster scale (AI fleets with thousands of nodes and controllers) one badly written client can fill the API server's seats and slow everyone, including the kubelets and controllers that keep the cluster alive. API Priority and Fairness (APF) is the built-in answer, and control-plane ads ask about it.

## Steps

1. **Run `setup.sh`.** Three pods of ServiceAccount `noisy` list pods in a tight loop.
2. **Look.** `kubectl get flowschemas` (lowest `matchingPrecedence` is tested first; the first match wins) and `kubectl get prioritylevelconfigurations`. Read `kubectl get --raw /metrics | grep apiserver_flowcontrol_rejected_requests_total` (labels `flow_schema`, `priority_level`, `reason`).
3. **Isolate.** Create PriorityLevelConfiguration `noisy-low` (Limited, 5 nominal shares, lend nothing, queue excess) and FlowSchema `noisy` (precedence 500, ByUser, the noisy SA, all resources). Try it yourself before reading `solution.sh`.
4. **Prove it.** `verify.sh` checks the objects, that a request made as the SA is classified into `noisy-low`, and that `/readyz` stays fast.
5. **Watch.** Re-read the metrics: rejections and queueing now land on `noisy-low`, not `global-default` or `workload-low`.
6. **Explain it.** When would you choose ByNamespace instead of ByUser? Why not just raise the client's QPS? (Answer: fix the client's list calls with informers and watches; APF protects everyone else while you do.)

## Cloud Foundation tie-back

Same as service quotas and API throttling in AWS: one noisy automation (a Lambda listing every resource every minute) can throttle the console and pipelines for the whole account. You isolate it, then fix the caller.

## Sources

- Kubernetes docs, API Priority and Fairness (kubernetes.io, opened in sweep cycle 42): FlowSchema matching order, ByUser and ByNamespace, the isolation pattern, nominal shares and lendablePercent, the rejected-requests metric and its labels, `flowcontrol.apiserver.k8s.io/v1`.
- The limitResponse and queuing field names, the 9000 precedence of the built-in service-accounts schema, the response header name and impersonation behaviour: from memory, not checked.
