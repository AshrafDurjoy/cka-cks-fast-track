#!/usr/bin/env python3
"""Convert plain ingress-nginx Ingress objects into a Gateway and HTTPRoutes. Status: unit tested on fixture objects; the output was
never applied to a cluster. This covers the simple subset only. For real migrations start from the official ingress2gateway tool and
use this to understand what it should produce.

Converted: host, path (Prefix and Exact), backend Service and port number, TLS (one HTTPS listener per host), rewrite-target with a
fixed path, ssl-redirect true (a second route on the http listener that redirects to https).
Skipped (the whole Ingress, with a reason): other controllers, other namespaces (needs a ReferenceGrant, not generated), annotations
with no Gateway API equivalent, canary Ingresses, ImplementationSpecific paths, named backend ports, two different TLS secrets for
one host.
Converted with a warning: annotations that need a policy or that this tool does not know. They are named in the route annotation
ingress-migration/unconverted and in the warnings. Annotation VALUES are never copied.

Field names checked against the Gateway API docs pages opened (see tests). Not checked: Gateway listener tls.mode and
certificateRefs, status code 301 for ssl-redirect (ingress-nginx used 308, from memory).

Use:  kubectl get ingress -A -o json | python3 converter.py --gateway-class <class> > gateway.yaml      (not run)
"""

import argparse
import sys

import yaml

import ingress_audit as ia

P = ia.PREFIX
PATH_TYPES = {"Prefix": "PathPrefix", "Exact": "Exact"}


def _items(data):
    if isinstance(data, dict) and data.get("kind") == "Ingress":
        return [data]
    if isinstance(data, dict) and isinstance(data.get("items"), list):
        return [i for i in data["items"] if isinstance(i, dict) and i.get("kind") == "Ingress"]
    raise ValueError("expected a kubectl List of Ingress objects or one Ingress")


def _true(v):
    return str(v).strip().lower() == "true"


def convert(data, gateway_class, gateway_name="web-gw", namespace=None):
    if not gateway_class:
        raise ValueError("gateway_class is required")
    items = _items(data)
    first = next((i for i in items if ia.uses_ingress_nginx(i) is True), None)
    namespace = namespace or ((first or {}).get("metadata", {}).get("namespace") or "default")
    routes, skipped, warnings = [], [], []
    listeners = {}  # host -> (listener name, secret)

    def skip(ing_id, reason):
        skipped.append({"ingress": ing_id, "reason": reason})

    for ing in items:
        md = ing.get("metadata") or {}
        iid = f"{md.get('namespace', 'default')}/{md.get('name', '?')}"
        ann = md.get("annotations") or {}
        if ia.uses_ingress_nginx(ing) is not True:
            skip(iid, "not an ingress-nginx Ingress")
            continue
        if md.get("namespace", "default") != namespace:
            skip(iid, f"namespace differs from the Gateway's ({namespace}): a cross-namespace ReferenceGrant is needed and is not generated")
            continue
        if _true(ann.get(P + "canary", "false")):
            skip(iid, "canary Ingress: merge it into the main route as backendRefs weights by hand (see cka/networking/10-gateway-canary-weights)")
            continue
        groups = {"none": [], "policy": [], "unknown": [], "translatable": []}
        for k in sorted(ann):
            c = ia.classify(k)
            if c:
                groups[c].append(k)
        if groups["none"]:
            skip(iid, "annotation(s) with no Gateway API equivalent: " + ", ".join(groups["none"]))
            continue
        spec = ing.get("spec") or {}
        tls_hosts, conflict = {}, None
        for t in spec.get("tls") or []:
            for h in t.get("hosts") or []:
                secret = t.get("secretName")
                other = listeners.get(h, (None, None))[1]
                if (other and other != secret) or (h in tls_hosts and tls_hosts[h] != secret):
                    conflict = h
                tls_hosts[h] = secret
        if conflict:
            skip(iid, f"host {conflict} has two different secrets across Ingresses; pick one before converting")
            continue

        bad, rule_docs = None, []
        for ri, rule in enumerate(spec.get("rules") or []):
            host, rules = rule.get("host"), []
            for p in ((rule.get("http") or {}).get("paths") or []):
                pt = p.get("pathType")
                if pt not in PATH_TYPES:
                    bad = f"path type {pt} on {p.get('path')} (regex or controller-specific matching) is not converted"
                    break
                svc = (p.get("backend") or {}).get("service") or {}
                port = (svc.get("port") or {})
                if "number" not in port:
                    bad = f"backend {svc.get('name')} uses a port name; HTTPRoute needs a port number, so look it up"
                    break
                r = {"matches": [{"path": {"type": PATH_TYPES[pt], "value": p.get("path", "/")}}],
                     "backendRefs": [{"name": svc.get("name"), "port": port["number"]}]}
                rw = ann.get(P + "rewrite-target")
                if rw is not None and pt == "Prefix" and str(rw).startswith("/") and "$" not in str(rw) and "(" not in str(rw):
                    r["filters"] = [{"type": "URLRewrite", "urlRewrite": {"path": {"type": "ReplacePrefixMatch", "replacePrefixMatch": str(rw)}}}]
                rules.append(r)
            if bad:
                break
            rule_docs.append((ri, host, rules))
        if bad:
            skip(iid, bad)
            continue

        for k in groups["policy"] + groups["unknown"]:
            warnings.append({"ingress": iid, "annotation": k, "reason": ia.NOTES["policy" if k in groups["policy"] else "unknown"]})
        handled = {P + "rewrite-target", P + "ssl-redirect", P + "force-ssl-redirect"}
        for k in groups["translatable"]:
            if k not in handled:
                warnings.append({"ingress": iid, "annotation": k, "reason": "translatable by hand; this tool does not convert it"})
        rw = ann.get(P + "rewrite-target")
        if rw is not None and not any("filters" in r for _, _, rs in rule_docs for r in rs):
            warnings.append({"ingress": iid, "annotation": P + "rewrite-target",
                             "reason": "capture groups or a non-prefix path: write the URLRewrite by hand"})
        redirect = _true(ann.get(P + "ssl-redirect", "false")) or _true(ann.get(P + "force-ssl-redirect", "false"))
        unconverted = ",".join(groups["policy"] + groups["unknown"])

        for ri, host, rules in rule_docs:
            rname = md["name"] if len(rule_docs) == 1 else f"{md['name']}-{ri}"
            host_tls = host in tls_hosts
            if host_tls and host not in listeners:
                listeners[host] = (f"https-{len(listeners) + 1}", tls_hosts[host])
            refs = []
            if not (redirect and host_tls):
                refs.append({"name": gateway_name, "sectionName": "http"})
            if host_tls:
                refs.append({"name": gateway_name, "sectionName": listeners[host][0]})
            route = {"apiVersion": "gateway.networking.k8s.io/v1", "kind": "HTTPRoute",
                     "metadata": {"name": rname, "namespace": namespace},
                     "spec": {"parentRefs": refs, "rules": rules}}
            if host:
                route["spec"]["hostnames"] = [host]
            if unconverted:
                route["metadata"]["annotations"] = {"ingress-migration/unconverted": unconverted}
            routes.append(route)
            if redirect and host_tls:
                routes.append({"apiVersion": "gateway.networking.k8s.io/v1", "kind": "HTTPRoute",
                               "metadata": {"name": f"{rname}-redirect", "namespace": namespace},
                               "spec": {"parentRefs": [{"name": gateway_name, "sectionName": "http"}], "hostnames": [host],
                                        "rules": [{"filters": [{"type": "RequestRedirect", "requestRedirect": {"scheme": "https", "statusCode": 301}}]}]}})
            elif redirect and not host_tls:
                warnings.append({"ingress": iid, "annotation": P + "ssl-redirect", "reason": "ssl-redirect without a TLS host: no https listener to redirect to"})

    gw_listeners = [{"name": "http", "protocol": "HTTP", "port": 80, "allowedRoutes": {"namespaces": {"from": "Same"}}}]
    for host, (lname, secret) in listeners.items():
        gw_listeners.append({"name": lname, "protocol": "HTTPS", "port": 443, "hostname": host,
                             "tls": {"mode": "Terminate", "certificateRefs": [{"name": secret}]},
                             "allowedRoutes": {"namespaces": {"from": "Same"}}})
    gateway = {"apiVersion": "gateway.networking.k8s.io/v1", "kind": "Gateway", "metadata": {"name": gateway_name, "namespace": namespace},
               "spec": {"gatewayClassName": gateway_class, "listeners": gw_listeners}}
    return {"gateway": gateway, "routes": routes, "skipped": skipped, "warnings": warnings}


def to_yaml(res):
    return yaml.safe_dump_all([res["gateway"]] + res["routes"], sort_keys=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--gateway-class", required=True)
    ap.add_argument("--gateway-name", default="web-gw")
    ap.add_argument("--namespace")
    ap.add_argument("file", nargs="?")
    a = ap.parse_args()
    try:
        src = open(a.file) if a.file else sys.stdin
        docs = [d for d in yaml.safe_load_all(src) if d]
        if not docs:
            raise ValueError("no objects in the input (did kubectl fail?)")
        data = docs[0] if len(docs) == 1 else {"kind": "List", "items": [x for d in docs for x in (d.get("items", [d]) if isinstance(d, dict) else [])]}
        res = convert(data, a.gateway_class, a.gateway_name, a.namespace)
    except (ValueError, yaml.YAMLError) as e:
        sys.exit(f"converter: {e}")
    sys.stdout.write(to_yaml(res))
    for s in res["skipped"]:
        print(f"SKIPPED {s['ingress']}: {s['reason']}", file=sys.stderr)
    for w in res["warnings"]:
        print(f"WARNING {w['ingress']}: {w['annotation']}: {w['reason']}", file=sys.stderr)
    sys.exit(1 if res["skipped"] else 0)
