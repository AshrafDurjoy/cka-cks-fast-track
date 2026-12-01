output "policy_json" {
  value       = local.policy_json
  description = "The rendered SCP document."
}

output "policy_id" {
  value       = var.create_policy ? aws_organizations_policy.this[0].id : null
  description = "SCP id, or null when create_policy is false."
}
