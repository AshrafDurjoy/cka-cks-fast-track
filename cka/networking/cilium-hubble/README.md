# Cilium and Hubble policy debugging (B74)

Status: unit and integration tested on fixtures; never run on a cluster. Free on the M1. Facts marked "not checked" were not confirmed against an official source.

A network policy that selects a pod for egress or ingress makes that direction default deny for the pod. Rules from all policies add up. The most common missing rule is DNS. Hubble shows each flow with a verdict, so you can see the drop instead of guessing.

## Files

| File | What it does |
| --- | --- |
| `kind-config.yaml` | A 3-node kind cluster with the default network plugin off. Nodes stay NotReady until Cilium is installed. |
| `versions.env`, `install.sh` | Installs Cilium with Hubble and Relay. Refuses to run until `CILIUM_CHART_VERSION` is pinned, and checks memory and disk first. |
| `workloads.yaml`, `policy-broken.yaml`, `policy-fixed.yaml` | A web pod, a client pod, the policy that drops DNS, and the fix. |
| `setup.sh`, `verify.sh`, `solution.sh`, `reset.sh` | The scenario, in the same shape as the other labs. |
| `hubble_explain.py` | Reads `hubble observe -o json` lines and explains the dropped flows in plain words. |
| `tests/`, `acceptance.md` | The six test levels. |

## Run (not run)

```bash
kind create cluster --name cilium --config cka/networking/cilium-hubble/kind-config.yaml
# pin CILIUM_CHART_VERSION in versions.env first
cka/networking/cilium-hubble/install.sh
cka/networking/cilium-hubble/setup.sh
kubectl --context kind-cilium -n kube-system exec ds/cilium -- hubble observe --verdict DROPPED -o json --last 100 \
  | python3 cka/networking/cilium-hubble/hubble_explain.py
cka/networking/cilium-hubble/solution.sh && cka/networking/cilium-hubble/verify.sh
```

## Limits

- Cilium has its own policy kinds with extra features. This lab uses the standard Kubernetes NetworkPolicy, which Cilium also enforces.
- The explainer knows one drop reason (POLICY_DENIED). Any other reason is printed as "not explained".
- Check one real Hubble JSON line against the field names in `hubble_explain.py` before you trust the output.
