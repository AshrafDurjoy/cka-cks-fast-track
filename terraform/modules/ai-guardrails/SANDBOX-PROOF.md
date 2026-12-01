# Sandbox proof for the AI guardrails (Project 2)

Lab: personal AWS Organization, one test OU, one member account
Status: not run
Cost: close to zero. EC2 calls are dry runs, the SageMaker call uses a role that does not exist, and the two Bedrock model calls ask for one token. Plan day 24, roadmap M14.

## Scenario

`terraform test` proves the policy text is right. This proves the policy works: from a member account in the test OU, attempt each guarded action and collect real AccessDenied responses, plus two control calls that must still be allowed.

## Solution

1. Apply the module to the test OU from the management account:
   ```bash
   cd terraform/modules/ai-guardrails && terraform test
   # in a root module: module "ai_guardrails" { source = "../modules/ai-guardrails", allowed_model_arns = [...], target_ids = ["ou-xxxx-xxxxxxxx"] }
   terraform apply
   ```
2. Sign in to the **member** account (SCPs never apply to the management account) and run:
   ```bash
   AWS_PROFILE=sandbox-member ALLOWED_REGION=eu-west-2 DENIED_REGION=us-east-1 \
   APPROVED_MODEL=<an approved model id> UNAPPROVED_MODEL=<an unapproved model id> \
   terraform/modules/ai-guardrails/tests/deny-tests.sh | tee docs/evidence/ai-guardrails-deny-results.md
   ```
3. Expect every row PASS. Paste the table into the Project 2 README with the date.

## Expected results

| Guardrail | Attempt | Expected |
| --- | --- | --- |
| DenyAIOutsideAllowedRegions | Bedrock call in a region not allowed | DENIED |
| DenyUnapprovedModels | Converse with a model not in `allowed_model_arns` | DENIED |
| Approved model (control) | Converse with an approved model | ALLOWED |
| DenyDisableInvocationLogging | Delete logging config (only when none exists and `CONFIRM_LOGGING_TEST=1`) | DENIED |
| DenyUntaggedAcceleratorInstances | `run-instances --dry-run` GPU type, no cost tag | DENIED |
| Tagged GPU instance (control) | Same, with the cost tag | ALLOWED |
| DenySageMakerWithoutVpc | Processing job with no VpcConfig | DENIED |

Control rows matter: a guardrail that denies everything also "passes" the deny rows. The controls prove it is targeted.

## Explanation

| Technique | Why |
| --- | --- |
| Run from a member account | SCPs do not restrict the management account; the script refuses to run there |
| `--dry-run` on EC2 | Authorisation is checked, nothing launches. `DryRunOperation` means allowed, `UnauthorizedOperation` means denied |
| Non-existent role on SageMaker | If the SCP is missing, the call is authorised and then fails validation, so no job is created |
| `maxTokens=1` on Bedrock | If the model guardrail is missing, the cost of finding out is one token |
| Skip the logging delete when a config exists | A missing guardrail must not be able to delete your real audit trail |
| Classifier plus bats tests | `classify` turns CLI output into DENIED, ALLOWED or UNKNOWN; `deny-tests.bats` tests it offline |

Error message texts and condition keys are from memory (not checked); if a row shows UNKNOWN, read the raw output and extend `classify`, with a bats test first.

## Break it and redo

1. Remove `DenyUntaggedAcceleratorInstances` from the module, apply, and watch the untagged dry run come back ALLOWED (FAIL).
2. Add the approved model to the unapproved slot by mistake and see the control row catch it.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

This is how a platform team should hand a guardrail to audit: policy as code with unit tests, applied to a test OU first, and a repeatable evidence run with positive and negative cases before promotion to production OUs. Interviewers for regulated firms ask exactly "how do you know the control works?".

## Sources

- AWS Organizations SCP docs and the AWS service authorization reference (Bedrock, EC2, SageMaker condition keys), per `docs/enterprise-patterns.md`: not opened this cycle, not checked.
