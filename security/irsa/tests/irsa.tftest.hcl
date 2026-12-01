# Run: cd security/irsa && terraform init && terraform test   (mock provider, no AWS). Status: not run.

mock_provider "aws" {}

variables {
  oidc_provider_arn = "arn:aws:iam::111111111111:oidc-provider/oidc.eks.eu-west-2.amazonaws.com/id/EXAMPLE"
  oidc_provider_url = "oidc.eks.eu-west-2.amazonaws.com/id/EXAMPLE"
  bucket_arn        = "arn:aws:s3:::acme-sandbox-models"
}

run "trust_is_one_service_account" {
  command = plan

  assert {
    condition     = jsondecode(aws_iam_role.web_reader.assume_role_policy).Statement[0].Condition.StringEquals["oidc.eks.eu-west-2.amazonaws.com/id/EXAMPLE:sub"] == "system:serviceaccount:sec-01:web-reader"
    error_message = "trust must name exactly one service account"
  }
}

run "policy_reads_one_bucket_only" {
  command = plan

  assert {
    condition = alltrue([
      for s in jsondecode(aws_iam_role_policy.read_one_bucket.policy).Statement :
      alltrue([for a in s.Action : startswith(a, "s3:Get") || a == "s3:ListBucket"])
    ])
    error_message = "only read actions are allowed"
  }

  assert {
    condition     = !strcontains(aws_iam_role_policy.read_one_bucket.policy, "\"Resource\":\"*\"")
    error_message = "no wildcard resource"
  }
}
