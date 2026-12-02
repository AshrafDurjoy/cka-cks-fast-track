# Budget first: email at 50% and 90% of the monthly amount. Status: not run.
# A budget alerts; it does not stop spend. Tear down with terraform destroy.

resource "azurerm_consumption_budget_resource_group" "lab" {
  name              = "aks-lab"
  resource_group_id = azurerm_resource_group.lab.id
  amount            = var.monthly_budget_gbp
  time_grain        = "Monthly"

  time_period {
    start_date = "2026-12-01T00:00:00Z"
  }

  notification {
    enabled        = true
    threshold      = 50
    operator       = "GreaterThan"
    contact_emails = [var.owner_email]
  }

  notification {
    enabled        = true
    threshold      = 90
    operator       = "GreaterThan"
    contact_emails = [var.owner_email]
  }
}
