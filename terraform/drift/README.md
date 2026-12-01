# Terraform drift report (B76)

Status: unit and integration tested, including a real plan made offline with Terraform v1.12.2; the lab and workflow are not run. Free on the M1.

Drift is a change made outside the code. It is also a security signal, because the change skipped review. Detect it on a schedule, fix it in code, and treat a delete or replace of a stateful resource as an incident.

## Files

| File | What it does |
| --- | --- |
| `drift_report.py` | Reads `terraform show -json <plan>`. Sorts changes into drift, intended change and danger. Prints attribute names, never values. Exit 0 nothing to flag, 1 drift, 2 danger. |
| `drift.yml` | A template workflow: scheduled read-only plan, report, issue on exit 1 or 2. Copy it into the repo that owns the code. Pin third-party actions to a commit SHA. |
| `lab/` | One `local_file` Terraform manages. Edit `motd.txt` by hand and plan. |
| `fake/real-*.json` | Real plan JSON from Terraform v1.12.2 (built-in `terraform_data` provider). |
| `tests/`, `acceptance.md` | The six test levels. |

## Use (not run)

```bash
terraform plan -out=tfplan && terraform show -json tfplan | python3 terraform/drift/drift_report.py
python3 terraform/drift/drift_report.py --stateful my_custom_database < plan.json
```

## Why not just use the plan exit code

`terraform plan -detailed-exitcode` returns 2 when there are changes, 1 on error and 0 when clean (search snippets). A refresh-only plan was reported to return 2 even with no changes (hashicorp/terraform issue 36403, snippet, not opened). The JSON report looks at the actual changes instead.

## Limits

- The stateful type list is a judgement. Add yours with `--stateful`.
- `resource_drift` only shows what a refresh found. A resource deleted by hand may show up as a create in `resource_changes`.
- A plan is a snapshot. Apply the saved plan file, not a fresh plan.

## Checked against the installed Terraform

`tools/tests/test_cli_flags.py` reads the help of Terraform 1.12.2 on the build machine and confirms `plan` has `-detailed-exitcode`, `-lock`, `-out`, `-refresh-only` and `-input`, `apply` has `-auto-approve`, and `show` has `-json`. The behaviour of `-detailed-exitcode` (0, 1, 2) and the refresh-only issue come from snippets and were not run against a drifted state.
