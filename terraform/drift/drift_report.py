#!/usr/bin/env python3
"""Sort a Terraform plan into drift, intended changes and dangerous changes. Status: unit tested on fixture plan JSON.

Input: the output of `terraform show -json <planfile>` (or `tofu show -json`). Output: a plain-words report and an exit code
for a scheduled job: 0 nothing to flag, 1 drift found (a change made outside the code), 2 a dangerous change (delete or
replace of a stateful resource). Attribute VALUES are never printed, only attribute names, because plans contain secrets.

Checked against the Terraform JSON format page (opened, partly truncated): `resource_changes[].change.actions` values
(no-op, create, read, update, delete, and the two replace pairs), `resource_drift` using the same structure, `action_reason`
and `replace_paths`. Real plans from terraform v1.12.2 (built-in provider, run offline here) also carry top-level `address`, `type`, `name`,
`mode` and `provider_name`. Not checked: the list of stateful types below, which is a judgement, not a Terraform fact. Add your own with --stateful.

Use:  terraform show -json tfplan | python3 drift_report.py      (not run)
"""

import json
import sys

STATEFUL = {
    "aws_db_instance", "aws_rds_cluster", "aws_s3_bucket", "aws_dynamodb_table", "aws_ebs_volume", "aws_efs_file_system",
    "aws_kms_key", "aws_route53_zone", "aws_elasticache_replication_group", "aws_opensearch_domain",
    "google_sql_database_instance", "google_storage_bucket", "google_bigquery_dataset",
    "azurerm_mssql_server", "azurerm_postgresql_flexible_server", "azurerm_storage_account", "azurerm_key_vault",
}
MAX_ATTRS = 10


def action_of(actions):
    a = list(actions or [])
    if a in (["no-op"], ["create"], ["read"], ["update"], ["delete"]):
        return a[0]
    if a in (["delete", "create"], ["create", "delete"]):
        return "replace"
    return "unknown"


def _attributes(change):
    before = change.get("before") or {}
    after = change.get("after") or {}
    if not isinstance(before, dict) or not isinstance(after, dict):
        return []
    sens = set()
    for key in ("before_sensitive", "after_sensitive"):
        s = change.get(key)
        if isinstance(s, dict):
            sens |= {k for k, v in s.items() if v}
    names = set()
    for k in set(before) | set(after):
        if before.get(k) != after.get(k):
            names.add("(sensitive)" if k in sens else k)
    names = sorted(names)
    if len(names) > MAX_ATTRS:
        names = names[:MAX_ATTRS] + [f"+{len(names) - MAX_ATTRS} more"]
    return names


def _entry(kind, item, stateful):
    ch = item.get("change", {})
    act = action_of(ch.get("actions"))
    rtype = item.get("type", "?")
    deletes = "delete" in (ch.get("actions") or [])
    if act == "unknown":
        sev = "warn"
    elif deletes:
        sev = "danger" if rtype in stateful else "warn"
    elif kind == "drift":
        sev = "warn"
    else:
        sev = "info"
    e = {"kind": kind, "action": act, "address": item.get("address", "?"), "type": rtype, "severity": sev,
         "attributes": _attributes(ch), "reason": ch.get("action_reason", ""),
         "replace_paths": [".".join(str(s) for s in p) for p in ch.get("replace_paths", [])]}
    return e


def analyse(plan, extra_stateful=()):
    if not isinstance(plan, dict) or not ({"format_version", "resource_changes", "resource_drift"} & set(plan)):
        raise ValueError("expected the JSON from `terraform show -json <planfile>`")
    stateful = STATEFUL | set(extra_stateful)
    entries = []
    changed = set()
    for item in plan.get("resource_changes") or []:
        act = action_of(item.get("change", {}).get("actions"))
        if act in ("no-op", "read"):
            continue
        e = _entry("change", item, stateful)
        entries.append(e)
        changed.add(e["address"])
    for item in plan.get("resource_drift") or []:
        if action_of(item.get("change", {}).get("actions")) == "no-op":
            continue
        e = _entry("drift", item, stateful)
        e["will_be_reverted"] = e["address"] in changed
        entries.append(e)
    order = {"danger": 0, "warn": 1, "info": 2}
    entries.sort(key=lambda e: (order[e["severity"]], e["kind"] != "drift", e["address"]))
    code = 2 if any(e["severity"] == "danger" for e in entries) else 1 if any(e["kind"] == "drift" for e in entries) else 0
    return {"entries": entries, "exit_code": code}


def report(plan, extra_stateful=()):
    a = analyse(plan, extra_stateful)
    es = a["entries"]
    drift = [e for e in es if e["kind"] == "drift"]
    out = []
    if not es:
        return "No drift and no changes in this plan.\n", 0
    out.append(f"{len(es)} item(s): {sum(e['severity'] == 'danger' for e in es)} dangerous, {len(drift)} drift.")
    for e in es:
        tag = "DANGER" if e["severity"] == "danger" else "DRIFT" if e["kind"] == "drift" else "WARN" if e["severity"] == "warn" else "CHANGE"
        line = f"{tag:6} {e['action']:8} {e['address']}"
        if e["attributes"]:
            line += f" (attributes: {', '.join(e['attributes'])})"
        if e["reason"]:
            line += f" reason: {e['reason']}"
        if e["replace_paths"]:
            line += f" because of: {', '.join(e['replace_paths'])}"
        if e.get("will_be_reverted"):
            line += " [this plan will undo the outside change]"
        out.append(line)
    if not drift:
        out.append("No drift detected.")
    return "\n".join(out) + "\n", a["exit_code"]


if __name__ == "__main__":
    extra = []
    args = sys.argv[1:]
    while args:
        if args[0] == "--stateful" and len(args) > 1:
            extra.append(args[1])
            args = args[2:]
        else:
            sys.exit("usage: drift_report.py [--stateful TYPE ...] < plan.json")
    try:
        text, code = report(json.load(sys.stdin), extra)
    except ValueError as e:
        sys.exit(f"drift_report: {e}")
    sys.stdout.write(text)
    sys.exit(code)
