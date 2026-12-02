# Budget first: alerts at 50% and 90% of the monthly amount. Status: not run.
# A budget alerts; it does not stop spend. Tear down with terraform destroy.

resource "google_billing_budget" "lab" {
  billing_account = var.billing_account_id
  display_name    = "gke-lab"

  budget_filter {
    projects = ["projects/${var.project_id}"]
  }

  amount {
    specified_amount {
      currency_code = "GBP"
      units         = tostring(var.monthly_budget_gbp)
    }
  }

  threshold_rules {
    threshold_percent = 0.5
  }
  threshold_rules {
    threshold_percent = 0.9
  }
}
