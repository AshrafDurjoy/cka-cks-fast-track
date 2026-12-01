variable "location" {
  description = "Azure region; London is uksouth"
  type        = string
  default     = "uksouth"
}

variable "owner_email" {
  description = "Who gets budget alerts"
  type        = string
}

variable "monthly_budget_gbp" {
  description = "Monthly budget amount; alerts at 50% and 90%"
  type        = number
  default     = 50
}

variable "gpu_vm_size" {
  description = "VM size for the GPU pool (availability in the region not checked)"
  type        = string
  default     = "Standard_NC4as_T4_v3"
}
