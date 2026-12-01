# Drift lab: one file Terraform manages. Change the file by hand, then run a plan and read it with drift_report.py.
# Needs the hashicorp/local provider, which `terraform init` downloads once (network on the M1). Status: not run.
terraform {
  required_version = ">= 1.4"
  required_providers {
    local = {
      source = "hashicorp/local"
    }
  }
}

resource "local_file" "motd" {
  filename = "${path.module}/motd.txt"
  content  = "managed by terraform\n"
}
