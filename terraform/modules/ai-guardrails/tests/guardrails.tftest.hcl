# Run: cd terraform/modules/ai-guardrails && terraform init && terraform test
# Uses a mock AWS provider, so no account or credentials are needed.

mock_provider "aws" {}

variables {
  allowed_model_arns = ["arn:aws:bedrock:eu-west-2::foundation-model/anthropic.*"]
  target_ids         = ["ou-test-12345678"]
}

run "has_every_guardrail" {
  command = plan

  assert {
    condition = alltrue([
      for sid in [
        "DenyAIOutsideAllowedRegions",
        "DenyUnapprovedModels",
        "DenyDisableInvocationLogging",
        "DenyUntaggedAcceleratorInstances",
        "DenySageMakerWithoutVpc",
      ] : contains(jsondecode(output.policy_json).Statement[*].Sid, sid)
    ])
    error_message = "A guardrail statement is missing."
  }
}

run "fits_scp_size_limit" {
  command = plan

  # SCPs have a 5,120 character limit (from memory, check the Organizations quotas page).
  assert {
    condition     = length(output.policy_json) <= 5120
    error_message = "SCP is over the size limit. Split it."
  }
}

run "regions_come_from_variable" {
  command = plan

  variables {
    allowed_regions = ["eu-west-2"]
  }

  assert {
    condition     = jsondecode(output.policy_json).Statement[0].Condition.StringNotEquals["aws:RequestedRegion"] == ["eu-west-2"]
    error_message = "Region list is not wired to var.allowed_regions."
  }
}

run "cost_tag_key_is_configurable" {
  command = plan

  variables {
    cost_tag_key = "Owner"
  }

  assert {
    condition     = can(jsondecode(output.policy_json).Statement[3].Condition.Null["aws:RequestTag/Owner"])
    error_message = "Cost tag key is not wired to var.cost_tag_key."
  }
}

run "attaches_to_each_target" {
  command = plan

  assert {
    condition     = length(aws_organizations_policy_attachment.this) == 1
    error_message = "Expected one attachment per target id."
  }
}

run "render_only_creates_nothing" {
  command = plan

  variables {
    create_policy = false
  }

  assert {
    condition     = length(aws_organizations_policy.this) == 0 && length(aws_organizations_policy_attachment.this) == 0
    error_message = "create_policy = false must not create resources."
  }
}

run "model_list_must_not_be_empty" {
  command = plan

  variables {
    allowed_model_arns = []
  }

  expect_failures = [var.allowed_model_arns]
}
