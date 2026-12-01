variable "region" {
  type    = string
  default = "eu-west-2"
}

variable "name" {
  type    = string
  default = "cka-lab"
}

variable "budget_usd" {
  type        = number
  default     = 50
  description = "Monthly budget. Alarm at 80 percent."
}

variable "alert_email" {
  type        = string
  description = "Where the budget alert goes. Set in terraform.tfvars (git-ignored)."
}
