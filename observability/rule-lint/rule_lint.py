#!/usr/bin/env python3
"""Lint Prometheus alert rules for mistakes that make an alert silent, noisy or stuck.

Works on plain rule files (`groups:`) and on PrometheusRule objects (`spec.groups`), several YAML documents per file. It reads text only. It does not
know your metrics, does not run PromQL and does not replace `promtool check rules`. It is a second pair of eyes for patterns that parse fine.

Checks (level, code):
  error  no-expr         an alert with no expr
  error  bad-for         `for` is not a duration like 5m
  error  counter-raw     a metric ending in _total used without rate() or increase(): the raw counter only ever grows
  error  stale-reason    last_terminated_reason used without a restart counter: the reason stays after the restart, so the alert keeps firing
  warn   no-for          no `for`, or 0: one bad scrape pages someone
  warn   short-range     a range under 2 minutes: rate() needs two samples and a missed scrape leaves a gap (assumes a 30s scrape, not measured here)
  warn   phase-no-owner  kube_pod_status_phase with no kube_pod_owner join: finished Job pods count too
  warn   divide-no-guard a division whose denominator can be 0 (NaN or +Inf) with no guard like `> 0`
  warn   no-severity / no-summary / no-runbook / duplicate-alert

Run:  python3 rule_lint.py [--strict] FILE...        exit 0 clean, 1 an error (or any finding with --strict), 2 bad usage.
Status: unit tests ran offline. Never run against a live Prometheus. The patterns come from the kubernetes-mixin alerts and a pull request
discussion about restart-reason alerts, read as search snippets only (pages not opened).
"""
import re
import sys
from dataclasses import dataclass

import yaml

UNIT = {"ms": 0.001, "s": 1, "m": 60, "h": 3600, "d": 86400, "w": 604800, "y": 31536000}
DURATION = re.compile(r"^(?:\d+(?:ms|s|m|h|d|w|y))+$")
PART = re.compile(r"(\d+)(ms|s|m|h|d|w|y)")
RANGE = re.compile(r"\[(\d+(?:ms|s|m|h|d|w|y)(?:\d+(?:ms|s|m|h|d|w|y))*)(?::[^\]]*)?\]")
COUNTER = re.compile(r"\b([A-Za-z_:][A-Za-z0-9_:]*_total)\b(\s*\{[^}]*\})?(\s*\[)?")
GUARD = re.compile(r">\s*0\s*\)|!=\s*0|\bclamp_min\(")
SUMMARY_KEYS = ("summary", "message", "description")
RUNBOOK_KEYS = ("runbook", "runbook_url")


@dataclass
class Finding:
    level: str
    code: str
    message: str
    alert: str = ""
    group: str = ""


def parse_duration(text):
    """Seconds for a Prometheus duration such as 90s, 5m, 1h30m. None when it is not one."""
    text = str(text).strip()
    if not DURATION.match(text):
        return None
    return sum(int(n) * UNIT[u] for n, u in PART.findall(text))


def ranges(expr):
    """Seconds for every [range] in an expression. For a subquery [5m:1m] only the range (5m) counts."""
    return [parse_duration(m) for m in RANGE.findall(expr)]


def _strip_braces_and_strings(expr):
    out, depth, quote = [], 0, None
    for ch in expr:
        if quote:
            if ch == quote:
                quote = None
            continue
        if ch in "\"'`":
            quote = ch
            continue
        if ch == "{":
            depth += 1
            continue
        if ch == "}":
            depth = max(0, depth - 1)
            continue
        if depth == 0:
            out.append(ch)
    return "".join(out)


def _unguarded_division(expr):
    plain = _strip_braces_and_strings(expr)
    for m in re.finditer(r"/", plain):
        rest = plain[m.end():].lstrip()
        if rest[:1].isdigit() or rest[:1] == ".":
            continue
        if GUARD.search(expr):
            continue
        return True
    return False


def lint_rule(rule):
    if not isinstance(rule, dict) or "alert" not in rule:
        return []
    name = str(rule.get("alert"))
    found = []

    def add(level, code, msg):
        found.append(Finding(level, code, msg, alert=name))

    expr = str(rule.get("expr") or "").strip()
    if not expr:
        add("error", "no-expr", "alert has no expr")
        return found
    if "for" in rule:
        secs = parse_duration(rule["for"])
        if secs is None:
            add("error", "bad-for", f"for: {rule['for']!r} is not a duration such as 5m")
        elif secs == 0:
            add("warn", "no-for", "for is 0: one bad scrape fires the alert")
    else:
        add("warn", "no-for", "no for: one bad scrape fires the alert")
    if any(r is not None and r < 120 for r in ranges(expr)):
        add("warn", "short-range", "a range under 2 minutes: rate() needs two samples and a missed scrape leaves a gap")
    if "last_terminated_reason" in expr and "restarts_total" not in expr:
        add("error", "stale-reason", "last_terminated_reason stays set after the restart; join with increase(kube_pod_container_status_restarts_total[..]) > 0")
    for m in COUNTER.finditer(expr):
        if not m.group(3):
            add("error", "counter-raw", f"{m.group(1)} is a counter used without rate() or increase()")
            break
    if "kube_pod_status_phase" in expr and "kube_pod_owner" not in expr:
        add("warn", "phase-no-owner", "kube_pod_status_phase without a kube_pod_owner join: finished Job pods are counted too")
    if _unguarded_division(expr):
        add("warn", "divide-no-guard", "the denominator can be 0 (NaN or +Inf); guard it, for example (denominator > 0)")
    labels = rule.get("labels") or {}
    ann = rule.get("annotations") or {}
    if "severity" not in labels:
        add("warn", "no-severity", "no severity label, so routing cannot tell page from ticket")
    if not any(k in ann for k in SUMMARY_KEYS):
        add("warn", "no-summary", "no summary, message or description annotation")
    if not any(k in ann for k in RUNBOOK_KEYS):
        add("warn", "no-runbook", "no runbook or runbook_url annotation")
    return found


def lint_doc(doc):
    if not isinstance(doc, dict):
        return []
    if isinstance(doc.get("items"), list):
        return [f for item in doc["items"] for f in lint_doc(item)]
    groups = doc.get("groups")
    if groups is None and isinstance(doc.get("spec"), dict):
        groups = doc["spec"].get("groups")
    findings, seen = [], set()
    for g in groups or []:
        gname = str((g or {}).get("name", ""))
        for r in (g or {}).get("rules") or []:
            for f in lint_rule(r):
                f.group = gname
                findings.append(f)
            if isinstance(r, dict) and "alert" in r:
                n = str(r["alert"])
                if n in seen:
                    findings.append(Finding("warn", "duplicate-alert", f"alert name {n} appears more than once in this document; check it is intended", alert=n, group=gname))
                seen.add(n)
    return findings


def lint_text(text):
    out = []
    for doc in yaml.safe_load_all(text):
        out.extend(lint_doc(doc))
    return out


def main(argv, out=None):
    out = out or sys.stdout
    strict = "--strict" in argv
    files = [a for a in argv if a != "--strict"]
    if not files:
        print("usage: rule_lint.py [--strict] FILE...", file=out)
        return 2
    worst = 0
    errors = warns = 0
    for path in files:
        try:
            with open(path, encoding="utf-8") as fh:
                findings = lint_text(fh.read())
        except OSError as e:
            print(f"{path}: cannot read: {e.strerror}", file=out)
            return 2
        except yaml.YAMLError as e:
            print(f"{path}: not valid YAML: {str(e).splitlines()[0]}", file=out)
            return 2
        for f in findings:
            print(f"{path}: {f.group}/{f.alert}: {f.level} {f.code}: {f.message}", file=out)
            errors += f.level == "error"
            warns += f.level == "warn"
    print(f"{errors} errors, {warns} warnings in {len(files)} files", file=out)
    if errors or (strict and warns):
        worst = 1
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
