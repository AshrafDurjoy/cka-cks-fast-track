# Acceptance and test map: B58 agent sandbox

Status: unit, integration and performance run on the build laptop; functional and end to end need the M1.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Sandbox policy rules, shipped manifests, bad example (8) | `python3 security/agent-sandbox/tests/test_check.py` | Build laptop | Pass |
| Integration | Checker on lab and bad files, install guard | `security/agent-sandbox/tests/integration.sh` | Build laptop | Pass |
| Functional | Probe runs under gVisor, no token, DNS only | `security/agent-sandbox/verify.sh` | M1 (kind) | Not run |
| End to end | Warm pool makes sandboxes; Python runs; internet blocked | `security/agent-sandbox/tests/e2e.sh` | M1 (kind, network) | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 10,000 templates checked under 1 s | `test_check.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a pod with hostNetwork, hostPath and privileged | the checker runs in CI | it fails with each reason | `python3 check_sandbox.py examples/bad-sandbox.yaml` |
| 2 | the sandbox namespace | agent code tries to reach the internet | it is blocked, DNS still works | `verify.sh` |
| 3 | CKS runtime sandboxing task | you get "run this pod under gVisor" | RuntimeClass with handler runsc, `runtimeClassName: gvisor`, proof with dmesg | `manifests/00-runtimeclass.yaml` |
| 4 | an interviewer asks "how do you run untrusted LLM-generated code?" | you answer in 4 minutes | strong runtime (gVisor or Kata), no credentials, default-deny egress with an allow-list, resource limits, warm pools for speed, audit what ran | README, spoken |
