# EKS lab (stage 3 and stage 9)

Not run. Not validated. Use a personal sandbox AWS account only, never a work account.

Order:
1. Apply the budget alarm first: `terraform apply` with the target set to `aws_budgets_budget.lab`.
2. Then `terraform apply` for everything.
3. `aws eks update-kubeconfig --name cka-lab --region eu-west-2`.
4. When done: `terraform destroy`. A NAT gateway and nodes bill every hour.

Put `alert_email = "you@example.com"` in `terraform.tfvars` (git-ignored).
