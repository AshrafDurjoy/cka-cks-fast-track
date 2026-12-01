# IRSA: an IAM role that only one Kubernetes service account can assume, with read access to one bucket.
# Status: not run. Condition keys are from memory (not checked); confirm on the EKS IRSA docs.
# Newer alternative: EKS Pod Identity (no OIDC trust policy to write). Compare both in the README.

locals {
  trust = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRoleWithWebIdentity"
      Principal = { Federated = var.oidc_provider_arn }
      Condition = {
        StringEquals = {
          "${var.oidc_provider_url}:sub" = "system:serviceaccount:${var.namespace}:${var.service_account}"
          "${var.oidc_provider_url}:aud" = "sts.amazonaws.com"
        }
      }
    }]
  })

  read_one_bucket = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["s3:ListBucket"], Resource = var.bucket_arn },
      { Effect = "Allow", Action = ["s3:GetObject"], Resource = "${var.bucket_arn}/*" },
    ]
  })
}

resource "aws_iam_role" "web_reader" {
  name               = "irsa-${var.namespace}-${var.service_account}"
  assume_role_policy = local.trust
}

resource "aws_iam_role_policy" "read_one_bucket" {
  name   = "read-one-bucket"
  role   = aws_iam_role.web_reader.id
  policy = local.read_one_bucket
}

output "role_arn" {
  value       = aws_iam_role.web_reader.arn
  description = "Put this in the service account annotation eks.amazonaws.com/role-arn."
}
