#!/usr/bin/env python3
"""Rank certificate expiry from `kubeadm certs check-expiration` text and from cert-manager Certificate objects. Status: unit tested on
fixture text and objects; never run against a real cluster.

Why: kubeadm client certificates expire after 1 year, and an expired one gives "x509: certificate has expired or is not yet valid",
a controller-manager that loses its lease and workers that go NotReady (search snippets from computingforgeeks, sailor.sh and
kubernetes.io, pages not opened). The outage is dated and predictable, so report it before it happens.

Levels (days left, from the EXPIRES column, not from the RESIDUAL TIME column): expired, critical (7 days or less), warning (30 days or
less, or cert-manager not Ready, renewal overdue, or no expiry known), ok. Change the limits with --critical-days and --warning-days.
Exit code: 2 for expired or critical, 1 for warning, 0 for ok, so a cron job or CI check can alert on it.

Not checked: the exact column layout of `kubeadm certs check-expiration` and the cert-manager field names status.notAfter,
status.renewalTime and the Ready condition (from memory).

Use:  kubeadm certs check-expiration | python3 cert_watch.py kubeadm       (not run)
      kubectl get certificates -A -o json | python3 cert_watch.py certmanager
"""

import argparse
import json
import re
import sys
from datetime import datetime, timezone

UTC = timezone.utc


def parse_kubeadm(text):
    rows, mode = [], None
    for line in text.splitlines():
        if line.startswith("CERTIFICATE AUTHORITY"):
            mode = "ca"
            continue
        if line.startswith("CERTIFICATE"):
            mode = "cert"
            continue
        if mode is None or not line.strip():
            continue
        cols = re.split(r"\s{2,}", line.strip())
        try:
            if mode == "cert" and len(cols) >= 5:
                name, exp, _res, _ca, ext = cols[:5]
            elif mode == "ca" and len(cols) >= 4:
                name, exp, _res, ext = cols[:4]
            else:
                continue
            when = datetime.strptime(exp.replace(" UTC", ""), "%b %d, %Y %H:%M").replace(tzinfo=UTC)
        except ValueError:
            continue
        rows.append({"name": name, "expires": when, "is_ca": mode == "ca", "external": ext.strip().lower() == "yes", "source": "kubeadm"})
    if not rows:
        raise ValueError("no certificate table found in the kubeadm output")
    return rows


def _time(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00")).astimezone(UTC)
    except ValueError:
        return None


def parse_certmanager(data):
    if not isinstance(data, dict) or not isinstance(data.get("items"), list):
        raise ValueError("expected a kubectl List of Certificate objects")
    rows = []
    for it in data["items"]:
        if not isinstance(it, dict) or it.get("kind") != "Certificate":
            continue
        md, st = it.get("metadata") or {}, it.get("status") or {}
        ready = any(c.get("type") == "Ready" and c.get("status") == "True" for c in st.get("conditions") or [])
        rows.append({"name": f"{md.get('namespace', 'default')}/{md.get('name', '?')}", "expires": _time(st.get("notAfter")),
                     "renewal": _time(st.get("renewalTime")), "ready": ready, "is_ca": False, "external": False, "source": "cert-manager"})
    return rows


def assess(rows, now, critical_days=7, warning_days=30):
    out = []
    for r in rows:
        notes = []
        exp = r.get("expires")
        days = None if exp is None else (exp - now).total_seconds() / 86400
        if days is None:
            level = "warning"
            notes.append("no expiry known")
        elif days < 0:
            level = "expired"
        elif days <= critical_days:
            level = "critical"
        elif days <= warning_days:
            level = "warning"
        else:
            level = "ok"
        overdue = bool(r.get("renewal") and r["renewal"] < now and days is not None and days >= 0)
        if overdue:
            notes.append("renewal time has passed and the certificate was not renewed")
            if level == "ok":
                level = "warning"
        if r.get("source") == "cert-manager" and not r.get("ready", True):
            notes.append("not Ready")
            if level == "ok":
                level = "warning"
        if r.get("external"):
            notes.append("externally managed: kubeadm will not renew it")
        out.append({**r, "days_left": days, "level": level, "renewal_overdue": overdue, "notes": "; ".join(notes)})
    out.sort(key=lambda x: (x["expires"] is None, x["expires"] or now))
    return out


def exit_code(assessed):
    levels = {a["level"] for a in assessed}
    if levels & {"expired", "critical"}:
        return 2
    return 1 if "warning" in levels else 0


def report(assessed, now, warning_days=30):
    bad = [a for a in assessed if a["level"] != "ok"]
    if not bad:
        return f"All certificates are more than {warning_days} days from expiry.\n"
    lines = [f"{len(bad)} of {len(assessed)} certificate(s) need attention (checked {now:%Y-%m-%d %H:%M} UTC)."]
    for a in bad:
        d = "no expiry known" if a["days_left"] is None else (f"expired {-a['days_left']:.0f} days ago" if a["days_left"] < 0 else f"{a['days_left']:.0f} days left")
        tag = "EXPIRED" if a["level"] == "expired" else a["level"].upper()
        line = f"{tag:8} {a['name']}: {d}"
        if a["notes"]:
            line += f" ({a['notes']})"
        lines.append(line)
    if any(a["source"] == "kubeadm" and a["level"] != "ok" and not a["is_ca"] and not a["external"] for a in bad):
        lines.append("Renew on each control plane node: kubeadm certs renew all, then restart the control plane static pods and copy the new admin.conf (check the lab README).")
    if any(a["source"] == "kubeadm" and a["is_ca"] and a["level"] != "ok" for a in bad):
        lines.append("A CA near expiry needs a planned rotation, not a renew command.")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("source", choices=["kubeadm", "certmanager"])
    ap.add_argument("--critical-days", type=int, default=7)
    ap.add_argument("--warning-days", type=int, default=30)
    ap.add_argument("--now", help="ISO time to use instead of the clock, for repeatable runs on fixtures")
    a = ap.parse_args()
    now = _time(a.now) if a.now else datetime.now(UTC)
    if now is None:
        sys.exit("cert_watch: --now is not an ISO time")
    try:
        text = sys.stdin.read()
        rows = parse_kubeadm(text) if a.source == "kubeadm" else parse_certmanager(json.loads(text))
    except ValueError as e:
        sys.exit(f"cert_watch: {e}")
    res = assess(rows, now, a.critical_days, a.warning_days)
    sys.stdout.write(report(res, now, a.warning_days))
    sys.exit(exit_code(res))
