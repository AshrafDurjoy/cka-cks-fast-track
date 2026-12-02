# Project 2: AI guardrails Terraform module

Status: not run. The module and its tests are in `terraform/modules/ai-guardrails`; this page packages them.

## What it proves

Governance for AI services as code: service control policies that limit regions and models, require logging and cost tags on GPU spend, with every deny proven by a test and in a sandbox account. This is the project closest to the day job, rebuilt from public sources only (`docs/enterprise-patterns.md`).

## Diagram

```
 terraform/modules/ai-guardrails
   variables (allowed regions, allowed model ids, required tags)
        |
        v
   SCP documents (jsonencode) --attach--> sandbox OU
        |                                      |
   terraform test (mock provider)        deny-tests.sh (dry runs against a fake role)
   proves the policy text                proves the deny happens in AWS
```

## Run it

| Command | Does | Free? |
| --- | --- | --- |
| `make p2-test` | `terraform fmt`, `validate`, `terraform test` with mocks | Yes |
| `make p2-proof` | Apply to a sandbox OU, run `deny-tests.sh`, record results | Needs an AWS sandbox account (no spend expected) |
| `make p2-down` | Detach and destroy the sandbox policies | Same |

## Numbers (fill from real runs)

| Measure | Value |
| --- | --- |
| Policy statements | |
| `terraform test` cases passing | |
| Deny tests proven in the sandbox | |
| Time to apply and prove from scratch | |

## Failure write-up

Write one about a policy that blocked something it should not have (for example an AWS-internal service call), how the sandbox test caught it, and the condition key that fixed it.

## Built from

`terraform/modules/ai-guardrails` (`main.tf`, `tests/guardrails.tftest.hcl`, `tests/deny-tests.sh`, `SANDBOX-PROOF.md`).
