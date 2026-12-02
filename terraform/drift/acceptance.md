# Acceptance and test map: B76 Terraform drift report

Status: unit, integration (including a live offline plan) and performance run on the build laptop. Functional and end to end need the M1 for the one-time `hashicorp/local` download.

| Level | What | Command | Ran where | Result |
| --- | --- | --- | --- | --- |
| Unit | Actions, drift, danger, secrets, real plans, report, workflow template (22 + 8) | `python3 terraform/drift/tests/test_drift_report.py`, `test_template.py` | Build laptop | Pass |
| Integration | Fixtures through the command line, then a real plan made with terraform v1.12.2 and the built-in provider | `terraform/drift/tests/integration.sh` | Build laptop | Pass |
| Functional | Apply the lab, edit the file by hand, plan, read the report | `terraform/drift/tests/functional.sh` | M1 | Not run |
| End to end | Integration then functional | `terraform/drift/tests/e2e.sh` | M1 | Not run |
| Acceptance | Table below | | Ashraf | Not run |
| Performance | 20,000 resources sorted in under 1 s (fake data) | `test_drift_report.py` (Performance) | Build laptop | Pass |

| # | Given | When | Then | Proving command |
| --- | --- | --- | --- | --- |
| 1 | a plan that deletes or replaces a database | you run the report | exit code 2 and the line says DANGER | `test_replacing_a_stateful_resource_is_danger_with_reason` |
| 2 | a plan with a changed password | you run the report | the attribute is named, its value never printed | `test_values_never_appear_only_attribute_names` |
| 3 | a real replace plan | you run the report | it names the attribute that forced the replace (`triggers_replace`) | `tests/integration.sh` |
| 4 | the scheduled workflow | drift appears | an issue is opened, nothing is applied, and no cloud keys are stored | `test_template.py` |
| 5 | an interviewer asks "how do you detect drift?" | you answer in 3 minutes | scheduled read-only plan, report from the plan JSON, issue on drift, fix in code not the console, why exit codes alone mislead | spoken |
| 6 | an interviewer asks "plan was clean, apply failed, why?" | you answer in 2 minutes | a plan is a snapshot; the world or state changed between plan and apply; apply the saved plan file and use locks | spoken |

Not checked: the stateful type list (a judgement), how `local_file` reports a hand-edited file, and the workflow's third-party action versions (pin to a SHA before use).
