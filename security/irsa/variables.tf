variable "oidc_provider_arn" {
  type        = string
  description = "The EKS cluster's IAM OIDC provider ARN (terraform/eks-lab module output oidc_provider_arn, not checked)."
}

variable "oidc_provider_url" {
  type        = string
  description = "Issuer host and path without https://, for example oidc.eks.<region>.amazonaws.com/id/<id>."
}

variable "namespace" {
  type    = string
  default = "sec-01"
}

variable "service_account" {
  type    = string
  default = "web-reader"
}

variable "bucket_arn" {
  type        = string
  description = "The one bucket this workload may read."
}
