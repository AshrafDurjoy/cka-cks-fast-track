variable "project_id" {
  description = "GCP project for the lab"
  type        = string
}

variable "billing_account_id" {
  description = "Billing account the budget is attached to"
  type        = string
}

variable "region" {
  description = "Region; London is europe-west2"
  type        = string
  default     = "europe-west2"
}

variable "owner_email" {
  description = "Who gets budget alerts"
  type        = string
}

variable "monthly_budget_gbp" {
  description = "Monthly budget in GBP; alerts at 50% and 90%"
  type        = number
  default     = 50
}

variable "gpu_machine_type" {
  description = "Machine type for the GPU pool (not checked for availability in the region)"
  type        = string
  default     = "g2-standard-8"
}

variable "gpu_type" {
  description = "Accelerator type (not checked)"
  type        = string
  default     = "nvidia-l4"
}
