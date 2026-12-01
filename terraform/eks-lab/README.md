# EKS lab (stage 3 and stage 9)

Not run. Not validated. Use a personal sandbox AWS account only, never a work account.

Order:
1. Apply the budget alarm first: `terraform apply` with the target set to `aws_budgets_budget.lab`.
2. Then `terraform apply` for everything.
3. `aws eks update-kubeconfig --name cka-lab --region eu-west-2`.
4. When done: `terraform destroy`. A NAT gateway and nodes bill every hour.

Put `alert_email = "you@example.com"` in `terraform.tfvars` (git-ignored).


**Free M1 path:** see `docs/m1-free-path.md` (row for this lesson). Do the free path first, then spend only to confirm what it cannot show.

## Sources

- `terraform-aws-modules/terraform-aws-eks` and `terraform-aws-modules/terraform-aws-vpc` examples, `aws-ia/terraform-aws-eks-blueprints`, per `docs/enterprise-patterns.md`: not opened this cycle, not checked.
