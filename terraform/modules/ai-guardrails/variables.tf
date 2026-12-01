variable "name" {
  type        = string
  default     = "ai-guardrails"
  description = "Name of the SCP."
}

variable "allowed_regions" {
  type        = list(string)
  default     = ["eu-west-2", "eu-west-1"]
  description = "Regions where AI services (Bedrock, SageMaker) may be called. Data residency."
}

variable "allowed_model_arns" {
  type        = list(string)
  description = "Bedrock model ARNs that may be invoked. Use wildcards per region, e.g. arn:aws:bedrock:eu-west-2::foundation-model/anthropic.*"

  validation {
    condition     = length(var.allowed_model_arns) > 0
    error_message = "List at least one model. An empty list would deny every model."
  }
}

variable "gpu_instance_patterns" {
  type        = list(string)
  default     = ["p*", "g*", "trn*", "inf*"]
  description = "EC2 instance types treated as accelerators."
}

variable "cost_tag_key" {
  type        = string
  default     = "CostCentre"
  description = "Tag that must be set when launching an accelerator instance."
}

variable "target_ids" {
  type        = set(string)
  default     = []
  description = "OU or account ids to attach the SCP to. Empty means create only, attach nothing."
}

variable "create_policy" {
  type        = bool
  default     = true
  description = "Set false to only render the JSON (for review or tests)."
}
