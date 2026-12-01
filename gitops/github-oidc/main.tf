# GitHub Actions OIDC trust for the lab: one read-only plan role, one apply role. Status: not run.
# Policies are built with jsonencode so terraform test can check them with a mock provider.
# Condition keys and the provider URL are from memory (not checked); confirm on the GitHub and AWS
# OIDC docs pages before applying. Personal sandbox account only.

locals {
  provider_url = "token.actions.githubusercontent.com"
  provider_arn = var.create_oidc_provider ? aws_iam_openid_connect_provider.github[0].arn : data.aws_iam_openid_connect_provider.github[0].arn

  plan_trust = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRoleWithWebIdentity"
      Principal = { Federated = local.provider_arn }
      Condition = {
        StringEquals = { "${local.provider_url}:aud" = "sts.amazonaws.com" }
        # Pull requests and main may plan.
        StringLike = { "${local.provider_url}:sub" = ["repo:${var.github_repo}:pull_request", "repo:${var.github_repo}:ref:refs/heads/main"] }
      }
    }]
  })

  apply_trust = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRoleWithWebIdentity"
      Principal = { Federated = local.provider_arn }
      Condition = {
        # Only jobs running in the protected "sandbox" environment may apply.
        StringEquals = {
          "${local.provider_url}:aud" = "sts.amazonaws.com"
          "${local.provider_url}:sub" = "repo:${var.github_repo}:environment:sandbox"
        }
      }
    }]
  })
}

resource "aws_iam_openid_connect_provider" "github" {
  count          = var.create_oidc_provider ? 1 : 0
  url            = "https://${local.provider_url}"
  client_id_list = ["sts.amazonaws.com"]
}

data "aws_iam_openid_connect_provider" "github" {
  count = var.create_oidc_provider ? 0 : 1
  url   = "https://${local.provider_url}"
}

resource "aws_iam_role" "plan" {
  name               = "gha-eks-lab-plan"
  assume_role_policy = local.plan_trust
}

resource "aws_iam_role" "apply" {
  name               = "gha-eks-lab-apply"
  assume_role_policy = local.apply_trust
}

resource "aws_iam_role_policy_attachment" "plan" {
  for_each   = var.plan_policy_arns
  role       = aws_iam_role.plan.name
  policy_arn = each.value
}

resource "aws_iam_role_policy_attachment" "apply" {
  for_each   = var.apply_policy_arns
  role       = aws_iam_role.apply.name
  policy_arn = each.value
}

output "plan_role_arn" {
  value = aws_iam_role.plan.arn
}

output "apply_role_arn" {
  value = aws_iam_role.apply.arn
}
