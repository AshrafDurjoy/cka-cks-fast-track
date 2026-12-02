# EKS, GKE and AKS side by side (backlog B37)

Lab: no cluster. Free on the M1: `terraform fmt`, `validate` and `terraform test` with mock providers. Creating any of the three clusters is paid (budget alarm first, `docs/m1-free-path.md`).
Status: not run. `terraform fmt -check` passes for all three roots; init, validate and test need the providers downloaded.

## Scenario

7 of 24 ads require GCP and 7 require Azure (`docs/research/ads.md`); this repo was AWS-only. Write the same lab cluster three times so you can answer "how would you do this on GKE or AKS?" with real names, and test each with a mock provider.

## Solution

```bash
for d in terraform/eks-lab terraform/gke-lab terraform/aks-lab; do
  terraform -chdir=$d fmt -check && terraform -chdir=$d init -backend=false -input=false && terraform -chdir=$d validate
done
terraform -chdir=terraform/gke-lab test
terraform -chdir=terraform/aks-lab test
```

## Explanation

| Concern | EKS (`terraform/eks-lab`) | GKE (`terraform/gke-lab`) | AKS (`terraform/aks-lab`) |
| --- | --- | --- | --- |
| Pod to cloud identity | IRSA or EKS Pod Identity (OIDC plus an IAM role) | Workload Identity (`<project>.svc.id.goog` pool, Google service account) | Workload identity (OIDC issuer plus a federated credential on a managed identity) |
| Human access | IAM roles mapped through access entries | Google IAM plus Kubernetes RBAC | Entra ID with Azure RBAC; local admin disabled |
| Pod networking | VPC CNI, pods get VPC IPs | VPC-native alias ranges (pods and services ranges) | Azure CNI overlay, pods get a private overlay CIDR |
| Private nodes | Private subnets plus NAT | `enable_private_nodes` | Nodes in a private subnet; private cluster optional |
| GPU pool | Managed node group or Karpenter, scaled to 0, taint | Node pool with `guest_accelerator`, min 0, taint, driver install by GKE | User node pool with GPU VM size, min 0, taint, Spot |
| Cost guardrail | AWS Budgets plus `CostCentre` tags | Billing budget plus labels | Consumption budget plus tags |
| Upgrades | Control plane version, then node groups | Release channels, surge upgrades | `automatic_upgrade_channel`, node image upgrades |

Interview point: the shape is the same everywhere (private nodes, workload identity, a tainted GPU pool that scales to zero, a budget); only the names change. Say the shape first, then the names.

## Break it and redo

1. Set the GKE GPU pool `min_node_count = 1` and watch the test fail.
2. Remove `local_account_disabled` from AKS and read the test message.
3. Add a NAT gateway to the GKE lab so private nodes can pull public images.

## Timed results

| Date | Attempt | Time | Notes |
| --- | --- | --- | --- |

## Cloud Foundation tie-back

Landing zones exist on all three clouds (Control Tower, Google Cloud's landing zone blueprints, Azure landing zones). The same controls map across: account or project or subscription vending, central logging, budgets, and identity federation instead of keys.

## Sources

- Terraform registry docs for `google_container_cluster`, `google_container_node_pool`, `google_billing_budget`, `azurerm_kubernetes_cluster`, `azurerm_kubernetes_cluster_node_pool`, `azurerm_consumption_budget_resource_group`; GKE and AKS workload identity docs: not opened this cycle, not checked.
