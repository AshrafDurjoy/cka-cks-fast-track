# AI guardrails module (step 8)

A Service Control Policy for AI workloads in a landing zone. This is where Cloud Foundation work meets AI platform work.

Status: written, NOT RUN. `terraform test` was not run (no install on the build machine).

| Guardrail | Risk it stops | Interview angle |
| --- | --- | --- |
| AI only in allowed regions | Data leaving the UK or EU | Data residency, regulator questions |
| Approved models only | Teams calling any model they like | Model governance, vendor risk |
| Logging cannot be turned off | No audit trail of prompts and outputs | Audit, incident response |
| GPU instances need a cost tag | Untracked GPU spend | FinOps, chargeback |
| SageMaker only inside a VPC | Public network paths to data | Network boundary, private endpoints |

## Use

```hcl
module "ai_guardrails" {
  source             = "../modules/ai-guardrails"
  allowed_model_arns = ["arn:aws:bedrock:eu-west-2::foundation-model/anthropic.*"]
  target_ids         = ["ou-xxxx-xxxxxxxx"]   # a sandbox OU first
}
```

## Test first (no AWS needed)

```bash
cd terraform/modules/ai-guardrails
terraform init
terraform test
```

The tests use a mock provider. They check every statement exists, the policy fits the SCP size limit, inputs are wired through, and `create_policy = false` creates nothing.

## Before applying in a sandbox

1. Check each condition key on the AWS service authorization reference pages.
2. Check how cross-region inference profiles change the model ARNs.
3. Apply to a test OU with one test account. Try each denied action and record the AccessDenied message.
4. SCPs do not affect the management account. Test from a member account.

Personal sandbox only. No work accounts, no work OU ids.

## Proving the denies

See `SANDBOX-PROOF.md` and `tests/deny-tests.sh` (offline classifier tests in `tests/deny-tests.bats`).

## Sources

- AWS Organizations SCP documentation and SCP examples, the AWS service authorization reference (Bedrock, EC2, SageMaker), per `docs/enterprise-patterns.md`: not opened this cycle, not checked.
