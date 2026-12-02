#!/usr/bin/env python3
"""Audit Ingress objects for a move off the retired ingress-nginx controller. Status: unit tested on fixture objects; never run on
a cluster.

Background (search snippets, pages not opened): the community ingress-nginx controller was announced as retired on 11 Nov 2025,
final releases came on 19 Mar 2026 and the repository was archived on 24 Mar 2026. No more releases or security patches.
Existing deployments keep running. The official migration tool is ingress2gateway.

This tool sorts each ingress-nginx annotation into one of three groups, a common way to plan the move:
- translatable: has a Gateway API equivalent (redirects, rewrites, canary weights and header matches).
- policy: needs a controller-specific policy or a newer or experimental Gateway API feature (body size, timeouts, rate limits, CORS,
  source ranges, external auth).
- none: no equivalent. The snippet annotations (arbitrary nginx config) are the main case, and were described as an unmaintainable
  security surface.
- unknown: an annotation this tool does not know. Look it up, do not assume.
The group lists are the course's judgement from memory and are NOT copied from ingress2gateway; they were not checked.
Annotation VALUES are never printed (they can hold URLs with credentials or config text).

Use:  kubectl get ingress -A -o json | python3 ingress_audit.py      (not run; exit 1 when a blocker is found)
"""

import sys

import yaml

PREFIX = "nginx.ingress.kubernetes.io/"
TRANSLATABLE = {"ssl-redirect", "force-ssl-redirect", "rewrite-target", "canary", "canary-weight", "canary-by-header",
                "canary-by-header-value", "canary-by-header-pattern", "canary-by-cookie", "app-root", "backend-protocol"}
POLICY = {"proxy-body-size", "proxy-connect-timeout", "proxy-read-timeout", "proxy-send-timeout", "whitelist-source-range",
          "allowlist-source-range", "limit-rps", "limit-rpm", "limit-connections", "enable-cors", "cors-allow-origin",
          "cors-allow-methods", "cors-allow-headers", "auth-url", "auth-signin", "auth-response-headers", "auth-type",
          "auth-secret", "proxy-buffer-size", "proxy-buffering", "upstream-vhost", "affinity", "session-cookie-name",
          "use-regex", "ssl-passthrough", "client-body-buffer-size", "proxy-next-upstream"}
NONE = {"configuration-snippet", "server-snippet", "auth-snippet", "stream-snippet", "modsecurity-snippet", "modsecurity-transaction-id"}

NOTES = {
    "none": "no Gateway API equivalent; snippets run arbitrary nginx config and were called an unmaintainable security surface. "
            "Rewrite the behaviour with standard filters or a gateway-specific policy, or drop it",
    "policy": "needs a controller-specific policy or a newer Gateway API feature (the Gateway API site lists user guides for timeouts, "
              "retries and CORS, so some of these may be native now); check what your chosen gateway supports",
    "translatable": "has a Gateway API equivalent (HTTPRoute filter, match or weight)",
    "unknown": "not known to this tool; look it up before you migrate",
}


def classify(key):
    if not isinstance(key, str) or not key.startswith(PREFIX):
        return None
    name = key[len(PREFIX):]
    if name in NONE:
        return "none"
    if name in POLICY:
        return "policy"
    if name in TRANSLATABLE:
        return "translatable"
    return "unknown"


def uses_ingress_nginx(ing):
    """True, False, or None when there is no class and no nginx annotation."""
    ann = (ing.get("metadata") or {}).get("annotations") or {}
    cls = (ing.get("spec") or {}).get("ingressClassName") or ann.get("kubernetes.io/ingress.class")
    if cls:
        return "nginx" in str(cls).lower()
    if any(classify(k) for k in ann):
        return True
    return None


def audit(data):
    if isinstance(data, dict) and data.get("kind") == "Ingress":
        items = [data]
    elif isinstance(data, dict) and isinstance(data.get("items"), list):
        items = [i for i in data["items"] if isinstance(i, dict) and i.get("kind") == "Ingress"]
    else:
        raise ValueError("expected a kubectl List of Ingress objects or one Ingress")
    out, s = [], {"total": 0, "nginx": 0, "other": 0, "unknown_class": 0, "blocked": 0, "needs_policy": 0}
    for ing in items:
        md = ing.get("metadata") or {}
        uses = uses_ingress_nginx(ing)
        e = {"namespace": md.get("namespace", "default"), "name": md.get("name", "?"), "uses_nginx": uses,
             "blockers": [], "needs_policy": [], "translatable": [], "unknown": []}
        s["total"] += 1
        if uses is True:
            s["nginx"] += 1
            for k in sorted((md.get("annotations") or {})):
                c = classify(k)
                if c:
                    target = {"none": "blockers", "policy": "needs_policy", "translatable": "translatable", "unknown": "unknown"}[c]
                    e[target].append({"annotation": k, "note": NOTES[c]})
            s["blocked"] += bool(e["blockers"])
            s["needs_policy"] += bool(e["needs_policy"])
        elif uses is False:
            s["other"] += 1
        else:
            s["unknown_class"] += 1
        out.append(e)
    return {"ingresses": out, "summary": s, "exit_code": 1 if s["blocked"] else 0}


def format_report(a):
    s = a["summary"]
    lines = ["ingress-nginx is retired (announced 11 Nov 2025, archived 24 Mar 2026, no more patches; snippets, not checked). "
             "Existing installs keep serving traffic but get no security fixes.",
             f"{s['total']} Ingress object(s): {s['nginx']} use ingress-nginx, {s['other']} use another class, "
             f"{s['unknown_class']} have no class. {s['blocked']} blocked, {s['needs_policy']} need a policy."]
    shown = False
    for i in a["ingresses"]:
        if not i["uses_nginx"]:
            continue
        for group, label in (("blockers", "BLOCKER"), ("needs_policy", "POLICY"), ("unknown", "CHECK")):
            for x in i[group]:
                lines.append(f"{label:7} {i['namespace']}/{i['name']}: {x['annotation']}: {x['note']}")
                shown = True
    if not a["summary"]["blocked"]:
        lines.append("No blockers found. Run ingress2gateway for the routing part and plan the policy items above." if shown
                     else "No blockers found. Run ingress2gateway for the routing part.")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    src = open(sys.argv[1]) if len(sys.argv) > 1 else sys.stdin
    try:
        docs = [d for d in yaml.safe_load_all(src) if d]
        if not docs:
            raise ValueError("no objects in the input (did kubectl fail?)")
        data = docs[0] if len(docs) == 1 else {"kind": "List", "items": [x for d in docs for x in (d.get("items", [d]) if isinstance(d, dict) else [])]}
        a = audit(data)
    except (ValueError, yaml.YAMLError) as e:
        sys.exit(f"ingress_audit: {e}")
    sys.stdout.write(format_report(a))
    sys.exit(a["exit_code"])
