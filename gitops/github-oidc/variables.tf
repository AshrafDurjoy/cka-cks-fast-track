variable "github_repo" {
  type        = string
  description = "owner/name of the repo allowed to assume the roles."
  default     = "AshrafDurjoy/cka-cks-fast-track"
}

variable "plan_policy_arns" {
  type        = set(string)
  description = "Managed policies for the plan role. Read-only, for example the AWS ReadOnlyAccess managed policy ARN."
  default     = []
}

variable "apply_policy_arns" {
  type        = set(string)
  description = "Managed policies for the apply role. Scope these to the lab; never AdministratorAccess in a shared account."
  default     = []
}

variable "create_oidc_provider" {
  type        = bool
  description = "False if the account already has the GitHub OIDC provider."
  default     = true
}
