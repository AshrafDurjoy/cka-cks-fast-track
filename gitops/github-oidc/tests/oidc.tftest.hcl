# Run: cd gitops/github-oidc && terraform init && terraform test   (mock provider, no AWS needed). Status: not run.

mock_provider "aws" {
  mock_resource "aws_iam_openid_connect_provider" {
    defaults = {
      arn = "arn:aws:iam::111111111111:oidc-provider/token.actions.githubusercontent.com"
    }
  }
  mock_data "aws_iam_openid_connect_provider" {
    defaults = {
      arn = "arn:aws:iam::111111111111:oidc-provider/token.actions.githubusercontent.com"
    }
  }
}

run "apply_role_trusts_only_the_sandbox_environment" {
  command = plan

  assert {
    condition     = jsondecode(aws_iam_role.apply.assume_role_policy).Statement[0].Condition.StringEquals["token.actions.githubusercontent.com:sub"] == "repo:AshrafDurjoy/cka-cks-fast-track:environment:sandbox"
    error_message = "apply trust must be scoped to the sandbox environment"
  }
}

run "plan_role_allows_pull_requests_and_main_only" {
  command = plan

  assert {
    condition = toset(jsondecode(aws_iam_role.plan.assume_role_policy).Statement[0].Condition.StringLike["token.actions.githubusercontent.com:sub"]) == toset([
      "repo:AshrafDurjoy/cka-cks-fast-track:pull_request",
      "repo:AshrafDurjoy/cka-cks-fast-track:ref:refs/heads/main",
    ])
    error_message = "plan trust must allow only pull requests and main"
  }
}

run "audience_is_sts" {
  command = plan

  assert {
    condition     = jsondecode(aws_iam_role.apply.assume_role_policy).Statement[0].Condition.StringEquals["token.actions.githubusercontent.com:aud"] == "sts.amazonaws.com"
    error_message = "audience must be sts.amazonaws.com"
  }
}

run "two_roles_with_different_names" {
  command = plan

  assert {
    condition     = aws_iam_role.plan.name != aws_iam_role.apply.name
    error_message = "plan and apply must be separate roles"
  }
}

run "existing_provider_is_reused" {
  command = plan

  variables {
    create_oidc_provider = false
  }

  assert {
    condition     = length(aws_iam_openid_connect_provider.github) == 0
    error_message = "must not create a second OIDC provider"
  }
}
