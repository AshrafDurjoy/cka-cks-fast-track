# Plan-only tests with a mock provider: no Google account, no network once the provider is cached.
# Written before main.tf. Status: not run. Run: terraform -chdir=terraform/gke-lab init -backend=false && terraform -chdir=terraform/gke-lab test

mock_provider "google" {}

variables {
  project_id         = "lab-project"
  billing_account_id = "000000-000000-000000"
  region             = "europe-west2"
  owner_email        = "owner@example.com"
}

run "private_cluster_with_workload_identity" {
  command = plan

  assert {
    condition     = google_container_cluster.lab.private_cluster_config[0].enable_private_nodes == true
    error_message = "nodes must have private IPs only"
  }
  assert {
    condition     = google_container_cluster.lab.workload_identity_config[0].workload_pool == "lab-project.svc.id.goog"
    error_message = "workload identity pool must be <project>.svc.id.goog"
  }
  assert {
    condition     = google_container_cluster.lab.remove_default_node_pool == true
    error_message = "manage node pools explicitly"
  }
}

run "gpu_pool_scales_from_zero_and_is_tainted" {
  command = plan

  assert {
    condition     = google_container_node_pool.gpu.autoscaling[0].min_node_count == 0
    error_message = "GPU pool must scale to zero when idle"
  }
  assert {
    condition     = google_container_node_pool.gpu.initial_node_count == 0
    error_message = "GPU pool starts with no nodes"
  }
  assert {
    condition     = anytrue([for t in google_container_node_pool.gpu.node_config[0].taint : t.key == "nvidia.com/gpu"])
    error_message = "GPU nodes must be tainted so only GPU pods land there"
  }
  assert {
    condition     = google_container_node_pool.gpu.node_config[0].labels["cost-centre"] == "ai-lab"
    error_message = "GPU nodes carry the cost label for chargeback"
  }
}

run "budget_alerts_before_spend" {
  command = plan

  assert {
    condition     = length(google_billing_budget.lab.threshold_rules) >= 2
    error_message = "budget needs at least two alert thresholds"
  }
}
