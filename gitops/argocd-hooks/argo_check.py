#!/usr/bin/env python3
"""Lint a GitOps tree for Argo CD hook, sync-wave and self-heal mistakes. Status: unit tested on temporary YAML trees; never run
against Argo CD.

Reads every .yaml and .yml file under a root (skipping folders named fake, lab, .git and node_modules), finds Application objects, resolves each app's source.path, and checks the
manifests in that path:
- unknown-hook-phase (error): a hook annotation with a value outside the known phases.
- bad-wave (error): a sync-wave that is not an integer.
- hook-without-delete-policy (warn): a hook with no hook-delete-policy, so leftovers from the last sync are not handled on purpose.
- migration-not-a-hook (warn): a Job named like a migration that is not a hook, so it is not ordered before the Deployment.
- selfheal-skips-hooks (warn): auto-sync with selfHeal on an app that has hooks. A CNCF blog post (20 Nov 2026, search snippet,
  page not opened) says healing drift never runs hooks, so hook work is skipped when a sync is only a heal.
- wave-order (warn): a workload in an earlier wave than a Namespace or CRD in the same app.
- postsync-no-rollback (info): a PostSync hook and no SyncFail hook. A failed PostSync hook marks the sync Failed but does not
  roll back (oneuptime guide snippet).
- app-path-missing, unreadable-yaml (warn).

Not checked (the Argo CD hooks docs page opened returned only navigation): the annotation names, the hook phase list, default
ordering of Namespaces and CRDs, and the default when a hook has no delete policy. They are from memory.

Use:  python3 argo_check.py gitops      (not run; exit 1 when an error or warning is found, info does not count)
"""

import os
import re
import sys

import yaml

try:
    _LOADER = yaml.CSafeLoader
except AttributeError:  # no libyaml
    _LOADER = yaml.SafeLoader

HOOK = "argocd.argoproj.io/hook"
DELETE = "argocd.argoproj.io/hook-delete-policy"
WAVE = "argocd.argoproj.io/sync-wave"
PHASES = {"PreSync", "Sync", "PostSync", "SyncFail", "PostDelete", "Skip"}
INFRA = {"Namespace", "CustomResourceDefinition"}
WORKLOADS = {"Deployment", "StatefulSet", "DaemonSet", "ReplicaSet", "Job", "CronJob", "Pod"}
MIGRATION = re.compile(r"migrat|schema", re.I)


SKIP_DIRS = {"fake", "lab", ".git", "node_modules", "__pycache__"}  # planted-fault fixtures and scratch copies are not real config


def _files(root):
    for d, dirs, names in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for n in sorted(names):
            if n.endswith((".yaml", ".yml")):
                yield os.path.join(d, n)


def _load(path, findings):
    try:
        with open(path) as f:
            return [d for d in yaml.load_all(f, Loader=_LOADER) if isinstance(d, dict)]
    except (yaml.YAMLError, OSError, UnicodeDecodeError):
        findings.append({"severity": "warn", "kind": "unreadable-yaml", "where": path, "detail": "file does not parse as YAML"})
        return []


def _ann(doc):
    return (doc.get("metadata") or {}).get("annotations") or {}


def _name(doc):
    return (doc.get("metadata") or {}).get("name", "?")


def _wave(doc):
    v = _ann(doc).get(WAVE)
    if v is None:
        return 0, None
    try:
        return int(str(v)), None
    except ValueError:
        return 0, v


def check(root):
    if not os.path.isdir(root):
        raise ValueError(f"not a directory: {root}")
    findings, cache, apps = [], {}, []

    def docs_of(path):
        if path not in cache:
            cache[path] = _load(path, findings)
        return cache[path]

    for p in _files(root):
        for d in docs_of(p):
            if d.get("kind") == "Application":
                apps.append((p, d))

    for app_file, app in apps:
        name = _name(app)
        rel = ((app.get("spec") or {}).get("source") or {}).get("path", "")
        target = next((c for c in (os.path.join(root, rel), os.path.join(os.path.dirname(os.path.abspath(root)), rel)) if rel and os.path.isdir(c)), None)
        if target is None:
            findings.append({"severity": "warn", "kind": "app-path-missing", "where": app_file, "detail": f"app {name}: path {rel!r} not found"})
            continue
        manifests = [(p, d) for p in _files(target) for d in docs_of(p)]
        hooks = []
        for p, d in manifests:
            a = _ann(d)
            if HOOK in a:
                phases = [x.strip() for x in str(a[HOOK]).split(",")]
                hooks.append((p, d, phases))
                bad = [x for x in phases if x not in PHASES]
                if bad:
                    findings.append({"severity": "error", "kind": "unknown-hook-phase", "where": p,
                                     "detail": f"{d.get('kind')}/{_name(d)}: hook phase {', '.join(bad)} is not one of {', '.join(sorted(PHASES))}"})
                if DELETE not in a:
                    findings.append({"severity": "warn", "kind": "hook-without-delete-policy", "where": p,
                                     "detail": f"{d.get('kind')}/{_name(d)}: set {DELETE} (BeforeHookCreation is the usual choice, not checked)"})
            elif d.get("kind") == "Job" and MIGRATION.search(_name(d)):
                findings.append({"severity": "warn", "kind": "migration-not-a-hook", "where": p,
                                 "detail": f"Job/{_name(d)} looks like a migration but has no {HOOK}: make it a PreSync hook so it runs before the Deployment"})
            _, bad_wave = _wave(d)
            if bad_wave is not None:
                findings.append({"severity": "error", "kind": "bad-wave", "where": p, "detail": f"{d.get('kind')}/{_name(d)}: sync-wave {bad_wave!r} is not an integer"})

        auto = ((app.get("spec") or {}).get("syncPolicy") or {}).get("automated")
        if hooks and isinstance(auto, dict) and auto.get("selfHeal"):
            findings.append({"severity": "warn", "kind": "selfheal-skips-hooks", "where": app_file,
                             "detail": f"app {name} has selfHeal on and {len(hooks)} hook(s); a heal is not a sync, so hooks do not run on it. "
                                       "Turn selfHeal off for this app or make the hook work safe to miss"})

        infra = [_wave(d)[0] for _, d in manifests if d.get("kind") in INFRA and HOOK not in _ann(d)]
        if infra:
            top = max(infra)
            for p, d in manifests:
                if d.get("kind") in WORKLOADS and HOOK not in _ann(d) and _wave(d)[0] < top:
                    findings.append({"severity": "warn", "kind": "wave-order", "where": p,
                                     "detail": f"{d.get('kind')}/{_name(d)} is in wave {_wave(d)[0]}, before a Namespace or CRD in wave {top}"})

        phases_all = {x for _, _, ph in hooks for x in ph}
        if "PostSync" in phases_all and "SyncFail" not in phases_all:
            findings.append({"severity": "info", "kind": "postsync-no-rollback", "where": app_file,
                             "detail": f"app {name}: a failed PostSync hook marks the sync Failed but nothing rolls back; add a SyncFail hook or a rollback runbook"})
    order = {"error": 0, "warn": 1, "info": 2}
    findings.sort(key=lambda f: (order[f["severity"]], f["kind"], f["where"]))
    return findings


def report(root):
    f = check(root)
    bad = [x for x in f if x["severity"] in ("error", "warn")]
    if not f:
        return "No Argo CD hook or wave problems found.\n", 0
    out = [f"{len(bad)} problem(s), {len(f) - len(bad)} note(s)."]
    for x in f:
        out.append(f"{x['severity'].upper():5} {x['kind']:28} {os.path.relpath(x['where'], root)}: {x['detail']}")
    return "\n".join(out) + "\n", 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: argo_check.py <gitops-directory>")
    try:
        text, code = report(sys.argv[1])
    except ValueError as e:
        sys.exit(f"argo_check: {e}")
    sys.stdout.write(text)
    sys.exit(code)
