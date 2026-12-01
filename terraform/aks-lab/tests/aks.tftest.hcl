# Plan-only tests with a mock provider: no Azure subscription needed. Written before main.tf. Status: not run.
# Run: terraform -chdir=terraform/aks-lab init -backend=false && terraform -chdir=terraform/aks-lab test

mock_provider "azurerm" {}

variables {
  location    = "uksouth"
  owner_email = "owner@example.com"
}

run "identity_and_network" {
  command = plan

  assert {
    condition     = azurerm_kubernetes_cluster.lab.oidc_issuer_enabled && azurerm_kubernetes_cluster.lab.workload_identity_enabled
    error_message = "OIDC issuer and workload identity must be on (no secrets in pods for Azure access)"
  }
  assert {
    condition     = azurerm_kubernetes_cluster.lab.network_profile[0].network_plugin_mode == "overlay"
    error_message = "use Azure CNI overlay so pods do not use VNet addresses"
  }
  assert {
    condition     = azurerm_kubernetes_cluster.lab.local_account_disabled == true
    error_message = "disable the local admin account; sign in with Entra ID"
  }
}

run "gpu_pool_scales_from_zero_and_is_tainted" {
  command = plan

  assert {
    condition     = azurerm_kubernetes_cluster_node_pool.gpu.min_count == 0
    error_message = "GPU pool must scale to zero when idle"
  }
  assert {
    condition     = contains(azurerm_kubernetes_cluster_node_pool.gpu.node_taints, "nvidia.com/gpu=present:NoSchedule")
    error_message = "GPU nodes must be tainted"
  }
  assert {
    condition     = azurerm_kubernetes_cluster_node_pool.gpu.tags["CostCentre"] == "ai-lab"
    error_message = "GPU pool carries the cost tag"
  }
}

run "budget_alerts_before_spend" {
  command = plan

  assert {
    condition     = length(azurerm_consumption_budget_resource_group.lab.notification) >= 2
    error_message = "budget needs at least two alert thresholds"
  }
}
