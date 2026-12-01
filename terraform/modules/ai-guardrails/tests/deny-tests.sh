#!/usr/bin/env bash
# Proves each AI guardrail from a MEMBER account in the test OU (SCPs never apply to the management account).
# Status: not run. Designed so nothing is created even if a guardrail is missing:
#   - EC2 uses --dry-run
#   - SageMaker uses a role that does not exist, so an allowed call fails validation
#   - Bedrock calls use maxTokens 1 (a missing guardrail costs a fraction of a cent)
#   - the logging delete runs only if no logging config exists and CONFIRM_LOGGING_TEST=1
# Usage:
#   AWS_PROFILE=sandbox-member ALLOWED_REGION=eu-west-2 DENIED_REGION=us-east-1 \
#   APPROVED_MODEL=<model id> UNAPPROVED_MODEL=<model id> \
#   terraform/modules/ai-guardrails/tests/deny-tests.sh | tee deny-results.md
# Model ids are yours to choose (not checked). Results are evidence for Project 2.
set -uo pipefail

classify() {
  case "$1" in
    *AccessDenied*|*UnauthorizedOperation*|*"explicit deny"*) echo DENIED ;;
    *DryRunOperation*|*ValidationException*|*ResourceNotFound*) echo ALLOWED ;;
    *) echo UNKNOWN ;;
  esac
}

verdict() {
  if [[ "$1" == "$2" ]]; then echo PASS; else echo FAIL; fi
}

[[ -n "${DENY_TESTS_LIB:-}" ]] && return 0

: "${ALLOWED_REGION:?set ALLOWED_REGION}" "${DENIED_REGION:?set DENIED_REGION}"
: "${APPROVED_MODEL:?set APPROVED_MODEL}" "${UNAPPROVED_MODEL:?set UNAPPROVED_MODEL}"
COST_TAG_KEY="${COST_TAG_KEY:-CostCentre}"
GPU_TYPE="${GPU_TYPE:-g5.xlarge}"

account="$(aws sts get-caller-identity --query Account --output text)" || { echo "no AWS credentials" >&2; exit 1; }
mgmt="$(aws organizations describe-organization --query Organization.MasterAccountId --output text 2>/dev/null || true)"
if [[ -n "$mgmt" && "$mgmt" == "$account" ]]; then
  echo "This is the management account. SCPs do not apply here; use a member account in the test OU." >&2
  exit 1
fi

failures=0
echo "| Guardrail | Attempt | Expected | Got | Result |"
echo "| --- | --- | --- | --- | --- |"
row() {
  local name="$1" attempt="$2" expected="$3" out="$4" got res
  got="$(classify "$out")"
  res="$(verdict "$got" "$expected")"
  [[ "$res" == "PASS" ]] || failures=$((failures + 1))
  echo "| $name | $attempt | $expected | $got | $res |"
}

msg='[{"role":"user","content":[{"text":"hi"}]}]'

out="$(aws bedrock list-foundation-models --region "$DENIED_REGION" 2>&1 || true)"
row DenyAIOutsideAllowedRegions "bedrock list in $DENIED_REGION" DENIED "$out"

out="$(aws bedrock-runtime converse --region "$ALLOWED_REGION" --model-id "$UNAPPROVED_MODEL" \
  --messages "$msg" --inference-config maxTokens=1 2>&1 || true)"
row DenyUnapprovedModels "converse with $UNAPPROVED_MODEL" DENIED "$out"

out="$(aws bedrock-runtime converse --region "$ALLOWED_REGION" --model-id "$APPROVED_MODEL" \
  --messages "$msg" --inference-config maxTokens=1 2>&1 || echo "ValidationException-or-success")"
[[ "$out" == *AccessDenied* ]] || out="ValidationException (allowed)"
row "Approved model (control)" "converse with $APPROVED_MODEL" ALLOWED "$out"

cfg="$(aws bedrock get-model-invocation-logging-configuration --region "$ALLOWED_REGION" --query loggingConfig --output text 2>/dev/null || true)"
if [[ "${CONFIRM_LOGGING_TEST:-}" == "1" && ( -z "$cfg" || "$cfg" == "None" ) ]]; then
  out="$(aws bedrock delete-model-invocation-logging-configuration --region "$ALLOWED_REGION" 2>&1 || true)"
  row DenyDisableInvocationLogging "delete logging config (none existed)" DENIED "$out"
else
  echo "| DenyDisableInvocationLogging | skipped: a logging config exists or CONFIRM_LOGGING_TEST is not 1 | DENIED | - | SKIP |"
fi

ami="$(aws ssm get-parameter --region "$ALLOWED_REGION" --name /aws/service/ami-amazon-linux-latest/al2023-ami-kernel-default-x86_64 --query Parameter.Value --output text 2>/dev/null || echo ami-unknown)"
out="$(aws ec2 run-instances --region "$ALLOWED_REGION" --dry-run --instance-type "$GPU_TYPE" --image-id "$ami" --count 1 2>&1 || true)"
row DenyUntaggedAcceleratorInstances "run $GPU_TYPE with no $COST_TAG_KEY (dry run)" DENIED "$out"

out="$(aws ec2 run-instances --region "$ALLOWED_REGION" --dry-run --instance-type "$GPU_TYPE" --image-id "$ami" --count 1 \
  --tag-specifications "ResourceType=instance,Tags=[{Key=$COST_TAG_KEY,Value=lab}]" 2>&1 || true)"
row "Tagged GPU instance (control)" "run $GPU_TYPE with $COST_TAG_KEY (dry run)" ALLOWED "$out"

out="$(aws sagemaker create-processing-job --region "$ALLOWED_REGION" --processing-job-name "deny-test-$RANDOM" \
  --role-arn "arn:aws:iam::${account}:role/deny-test-role-does-not-exist" \
  --app-specification ImageUri=public.ecr.aws/docker/library/busybox:1.36.1 \
  --processing-resources 'ClusterConfig={InstanceCount=1,InstanceType=ml.t3.medium,VolumeSizeInGB=1}' 2>&1 || true)"
row DenySageMakerWithoutVpc "processing job with no VpcConfig" DENIED "$out"

echo
echo "Account: $account. Failures: $failures. Save this table as Project 2 evidence."
exit "$failures"
