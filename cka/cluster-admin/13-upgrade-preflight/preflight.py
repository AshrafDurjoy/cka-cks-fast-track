#!/usr/bin/env python3
"""Pre-upgrade scan: manifests that use API versions removed by the target Kubernetes version, and static pod manifests that
reference API objects (not allowed from v1.37). Status: unit tested on temporary YAML; never run on a node.

Sources: the v1.37 static pod rule comes from search snippets of the Kubernetes v1.37 sneak peek and upgrade summaries (pages not
opened): static pods can no longer reference Secrets or ConfigMaps, and the PreventStaticPodAPIReferences feature gate that allowed
it was removed. Which other references are covered is not checked here: this tool also flags PersistentVolumeClaims, ServiceAccounts
and image pull Secrets as a cautious reading. The removed-API table is from memory of the Kubernetes Deprecated API Migration Guide
(not opened, not compared). A manifest file only shows what is in files: use `kubectl get --raw /metrics` apiserver_requested_deprecated_apis
or a tool such as pluto against a live cluster for what is really being called.

Use:  python3 preflight.py --manifests ./manifests --target 1.37 [--static-pods /etc/kubernetes/manifests]      (not run)
"""

import argparse
import os
import re
import sys

import yaml

try:
    _LOADER = yaml.CSafeLoader
except AttributeError:
    _LOADER = yaml.SafeLoader

SKIP_DIRS = {".git", "node_modules", "__pycache__"}
SINCE_STATIC = "v1.37 (search snippets: static pods can no longer reference API objects)"

# (apiVersion, kind or "*", removed in, replacement). First match wins, so specific kinds come before "*".
REMOVED = [
    ("extensions/v1beta1", "Ingress", "1.22", "networking.k8s.io/v1"),
    ("extensions/v1beta1", "PodSecurityPolicy", "1.16", "policy/v1beta1, then Pod Security Admission (no replacement object)"),
    ("extensions/v1beta1", "NetworkPolicy", "1.16", "networking.k8s.io/v1"),
    ("extensions/v1beta1", "*", "1.16", "apps/v1 (Deployment, DaemonSet, ReplicaSet)"),
    ("apps/v1beta1", "*", "1.16", "apps/v1"),
    ("apps/v1beta2", "*", "1.16", "apps/v1"),
    ("networking.k8s.io/v1beta1", "Ingress", "1.22", "networking.k8s.io/v1"),
    ("networking.k8s.io/v1beta1", "IngressClass", "1.22", "networking.k8s.io/v1"),
    ("apiextensions.k8s.io/v1beta1", "CustomResourceDefinition", "1.22", "apiextensions.k8s.io/v1"),
    ("admissionregistration.k8s.io/v1beta1", "MutatingWebhookConfiguration", "1.22", "admissionregistration.k8s.io/v1"),
    ("admissionregistration.k8s.io/v1beta1", "ValidatingWebhookConfiguration", "1.22", "admissionregistration.k8s.io/v1"),
    ("rbac.authorization.k8s.io/v1beta1", "*", "1.22", "rbac.authorization.k8s.io/v1"),
    ("certificates.k8s.io/v1beta1", "CertificateSigningRequest", "1.22", "certificates.k8s.io/v1"),
    ("scheduling.k8s.io/v1beta1", "PriorityClass", "1.22", "scheduling.k8s.io/v1"),
    ("storage.k8s.io/v1beta1", "CSIStorageCapacity", "1.27", "storage.k8s.io/v1"),
    ("storage.k8s.io/v1beta1", "StorageClass", "1.22", "storage.k8s.io/v1"),
    ("storage.k8s.io/v1beta1", "CSIDriver", "1.22", "storage.k8s.io/v1"),
    ("storage.k8s.io/v1beta1", "CSINode", "1.22", "storage.k8s.io/v1"),
    ("storage.k8s.io/v1beta1", "VolumeAttachment", "1.22", "storage.k8s.io/v1"),
    ("batch/v1beta1", "CronJob", "1.25", "batch/v1"),
    ("policy/v1beta1", "PodDisruptionBudget", "1.25", "policy/v1"),
    ("policy/v1beta1", "PodSecurityPolicy", "1.25", "Pod Security Admission (no replacement object)"),
    ("discovery.k8s.io/v1beta1", "EndpointSlice", "1.25", "discovery.k8s.io/v1"),
    ("events.k8s.io/v1beta1", "Event", "1.25", "events.k8s.io/v1"),
    ("node.k8s.io/v1beta1", "RuntimeClass", "1.25", "node.k8s.io/v1"),
    ("autoscaling/v2beta1", "HorizontalPodAutoscaler", "1.25", "autoscaling/v2"),
    ("autoscaling/v2beta2", "HorizontalPodAutoscaler", "1.26", "autoscaling/v2"),
    ("flowcontrol.apiserver.k8s.io/v1beta1", "*", "1.26", "flowcontrol.apiserver.k8s.io/v1"),
    ("flowcontrol.apiserver.k8s.io/v1beta2", "*", "1.29", "flowcontrol.apiserver.k8s.io/v1"),
    ("flowcontrol.apiserver.k8s.io/v1beta3", "*", "1.32", "flowcontrol.apiserver.k8s.io/v1"),
]


def parse_version(text):
    m = re.match(r"^v?(\d+)\.(\d+)(?:\.\d+)?$", str(text).strip())
    if not m:
        raise ValueError(f"bad Kubernetes version {text!r}, expected something like 1.37")
    return int(m[1]), int(m[2])


def _yaml_files(root):
    if not os.path.isdir(root):
        raise ValueError(f"not a directory: {root}")
    for d, dirs, names in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for n in sorted(names):
            if n.endswith((".yaml", ".yml")):
                yield os.path.join(d, n)


def _docs(path):
    with open(path) as f:
        out = []
        for d in yaml.load_all(f, Loader=_LOADER):
            if isinstance(d, dict):
                if d.get("kind") == "List" and isinstance(d.get("items"), list):
                    out += [i for i in d["items"] if isinstance(i, dict)]
                else:
                    out.append(d)
        return out


def scan_manifests(root, target):
    t = parse_version(target)
    findings = []
    for p in _yaml_files(root):
        try:
            docs = _docs(p)
        except (yaml.YAMLError, OSError, UnicodeDecodeError):
            findings.append({"kind": "unreadable-yaml", "file": p, "name": "", "api_version": "", "removed_in": "", "replacement": ""})
            continue
        for d in docs:
            api, kind = d.get("apiVersion"), d.get("kind")
            for rule_api, rule_kind, removed, repl in REMOVED:
                if api == rule_api and rule_kind in ("*", kind):
                    if parse_version(removed) <= t:
                        findings.append({"kind": kind, "file": p, "name": (d.get("metadata") or {}).get("name", "?"),
                                         "api_version": api, "removed_in": removed, "replacement": repl})
                    break
    return findings


def _refs(spec):
    out = []
    for v in spec.get("volumes") or []:
        if "secret" in v:
            out.append(("Secret", (v["secret"] or {}).get("secretName")))
        if "configMap" in v:
            out.append(("ConfigMap", (v["configMap"] or {}).get("name")))
        if "persistentVolumeClaim" in v:
            out.append(("PersistentVolumeClaim", (v["persistentVolumeClaim"] or {}).get("claimName")))
        for s in ((v.get("projected") or {}).get("sources") or []):
            if "secret" in s:
                out.append(("Secret", (s["secret"] or {}).get("name")))
            if "configMap" in s:
                out.append(("ConfigMap", (s["configMap"] or {}).get("name")))
    for c in (spec.get("containers") or []) + (spec.get("initContainers") or []):
        for e in c.get("env") or []:
            vf = e.get("valueFrom") or {}
            if "secretKeyRef" in vf:
                out.append(("Secret", vf["secretKeyRef"].get("name")))
            if "configMapKeyRef" in vf:
                out.append(("ConfigMap", vf["configMapKeyRef"].get("name")))
        for e in c.get("envFrom") or []:
            if "secretRef" in e:
                out.append(("Secret", e["secretRef"].get("name")))
            if "configMapRef" in e:
                out.append(("ConfigMap", e["configMapRef"].get("name")))
    for s in spec.get("imagePullSecrets") or []:
        out.append(("Secret", s.get("name")))
    if spec.get("serviceAccountName"):
        out.append(("ServiceAccount", spec["serviceAccountName"]))
    return [(k, n) for k, n in out if n]


def scan_static_pods(root):
    findings = []
    for p in _yaml_files(root):
        try:
            docs = _docs(p)
        except (yaml.YAMLError, OSError, UnicodeDecodeError):
            findings.append({"pod": "", "file": p, "reference": "unreadable-yaml", "since": "", "fix": "fix the YAML"})
            continue
        for d in docs:
            if d.get("kind") != "Pod":
                continue
            for kind, name in _refs(d.get("spec") or {}):
                findings.append({"pod": (d.get("metadata") or {}).get("name", "?"), "file": p, "reference": f"{kind}/{name}",
                                 "since": SINCE_STATIC,
                                 "fix": "put the data on the node and mount it with a hostPath volume (as kubeadm does for certificates), "
                                        "or run this as a normal workload instead of a static pod"})
    return findings


def report(manifests, static_dir, target):
    t = parse_version(target)
    out, bad = [], 0
    if manifests:
        f = scan_manifests(manifests, target)
        bad += len(f)
        if not f:
            out.append(f"No removed API versions found in {manifests} for target {target}.")
        for x in f:
            if x["kind"] == "unreadable-yaml":
                out.append(f"UNREADABLE {os.path.relpath(x['file'], manifests)}")
            else:
                out.append(f"REMOVED   {x['kind']}/{x['name']} uses {x['api_version']}, removed in {x['removed_in']}: use {x['replacement']} "
                           f"({os.path.relpath(x['file'], manifests)})")
    if static_dir:
        if t < (1, 37):
            out.append(f"Static pod API references are only forbidden from v1.37; the target is {target}, so they were not checked.")
        else:
            f = scan_static_pods(static_dir)
            bad += len(f)
            if not f:
                out.append(f"No API object references in the static pods in {static_dir}.")
            for x in f:
                out.append(f"STATIC    pod {x['pod']} references {x['reference']} ({os.path.relpath(x['file'], static_dir)}): {x['fix']}")
    return "\n".join(out) + "\n", 1 if bad else 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--manifests")
    ap.add_argument("--static-pods")
    ap.add_argument("--target", required=True)
    a = ap.parse_args()
    if not (a.manifests or a.static_pods):
        sys.exit("preflight: give --manifests and/or --static-pods")
    try:
        text, code = report(a.manifests, a.static_pods, a.target)
    except ValueError as e:
        sys.exit(f"preflight: {e}")
    sys.stdout.write(text)
    sys.exit(code)
