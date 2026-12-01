# 01. Audit log: who read the secret?

Lab: kind-cks (audit logging is on in `cks/_lab/kind-cks.yaml`)
Status: not run

## Scenario

Two service accounts in `cks-rt-01`, `reporter` and `auditor`, are allowed to read secret `db-pass`. One of them did. Find which one from the API server audit log and write its full name (`system:serviceaccount:<ns>:<name>`) to `answer.txt` in this folder.

```bash
cks/runtime/01-audit-who-read-secret/setup.sh
```

## Solution

```bash
docker exec cks-control-plane grep '"name":"db-pass"' /var/log/kubernetes/audit/audit.log | tail -3
# read "verb", "user", and "impersonatedUser" in each event
docker exec cks-control-plane grep '"name":"db-pass"' /var/log/kubernetes/audit/audit.log \
  | grep '"verb":"get"' | grep -o '"impersonatedUser":{"username":"[^"]*"'
echo "system:serviceaccount:cks-rt-01:reporter" > cks/runtime/01-audit-who-read-secret/answer.txt
```

## Explanation

| Item | What it is | How to check |
| --- | --- | --- |
| Audit log | One JSON line per request stage, written by the API server | `--audit-log-path` in the apiserver manifest |
| Audit policy | Rules deciding what is logged and at which level (None, Metadata, Request, RequestResponse) | `cks/_lab/audit-policy.yaml` |
| Secrets at Metadata level | Who, what, when, without the secret value in the log | Never log Secrets at Request or RequestResponse |
| `user` versus `impersonatedUser` | Who sent the request, and who they acted as with `--as` | Both fields in the event |
| `stage` | RequestReceived, ResponseComplete and others; a policy can omit stages | `omitStages` in the policy |

On the exam the log path and policy come from the API server manifest flags. In production the log is shipped off the node to a central store.

## Break it and redo

```bash
cks/runtime/01-audit-who-read-secret/reset.sh
cks/runtime/01-audit-who-read-secret/setup.sh
cks/runtime/01-audit-who-read-secret/verify.sh
```

Variant: change the audit policy so `get` on Secrets in `cks-rt-01` is logged at `Metadata` and everything else in that namespace at `None`, restart the API server, and confirm the read still appears.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is the Kubernetes version of a CloudTrail investigation: who called GetSecretValue, as which role, from where. Same controls: log at metadata level, ship to a separate log archive account, restrict who can read the logs, alert on unusual access.

## Sources

- Kubernetes docs "Auditing": not opened this cycle, not checked.
