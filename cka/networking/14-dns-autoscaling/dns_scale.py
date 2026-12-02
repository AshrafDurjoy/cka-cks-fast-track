#!/usr/bin/env python3
"""Work out how many CoreDNS replicas the cluster proportional autoscaler will ask for, and lint its ConfigMap.

Reads the `coredns-autoscaler` ConfigMap (YAML or JSON) or a bare JSON object with a `linear` or `ladder` key. It reads text only and never talks to a cluster.

From the AKS CoreDNS autoscaling page (opened):
  linear: replicas = max( ceil(cores / coresPerReplica), ceil(nodes / nodesPerReplica) ), kept inside [min, max]
  ladder: two step tables, coresToReplicas and nodesToReplicas, each a list of [threshold, replicas]; the answer is the larger of the two
  the page recommends at least two CoreDNS replicas
From memory, NOT checked: the keys min, max, preventSinglePointFailure and includeUnschedulableNodes, that a value below the first ladder step gives
0 replicas, and that preventSinglePointFailure means "at least 2 when there is more than one node".

Run:  python3 dns_scale.py FILE [--nodes 1,10,100] [--cores-per-node 4]     exit 0 no errors, 1 an error, 2 bad usage or unreadable input.
"""
import json
import math
import sys
from dataclasses import dataclass

import yaml

LINEAR_KEYS = {"coresPerReplica", "nodesPerReplica", "min", "max", "preventSinglePointFailure", "includeUnschedulableNodes"}
DEFAULT_SIZES = [1, 3, 10, 50, 100, 500]


@dataclass
class Finding:
    level: str
    code: str
    message: str


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def replicas_linear(cfg, nodes, cores):
    parts = []
    if cfg.get("coresPerReplica"):
        parts.append(math.ceil(cores / cfg["coresPerReplica"]))
    if cfg.get("nodesPerReplica"):
        parts.append(math.ceil(nodes / cfg["nodesPerReplica"]))
    n = max(parts) if parts else 0
    if cfg.get("min") is not None:
        n = max(n, int(cfg["min"]))
    if cfg.get("preventSinglePointFailure") and nodes > 1:
        n = max(n, 2)
    if cfg.get("max") is not None and cfg["max"] != "":
        n = min(n, int(cfg["max"]))
    return n


def _step(table, value):
    best = 0
    for threshold, reps in table or []:
        if threshold <= value:
            best = reps
    return best


def replicas_ladder(cfg, nodes, cores):
    return max(_step(cfg.get("coresToReplicas"), cores), _step(cfg.get("nodesToReplicas"), nodes))


def replicas(mode, cfg, nodes, cores):
    return replicas_linear(cfg, nodes, cores) if mode == "linear" else replicas_ladder(cfg, nodes, cores)


def _inner(v, mode):
    if isinstance(v, dict):
        return v
    try:
        out = json.loads(v)
    except (TypeError, ValueError) as e:
        raise ValueError(f"the {mode} value is not valid JSON: {e}") from None
    if not isinstance(out, dict):
        raise ValueError(f"the {mode} value must be a JSON object")
    return out


def parse_configmap(text):
    if not text.strip():
        raise ValueError("empty input")
    doc = yaml.safe_load(text)
    if not isinstance(doc, dict):
        raise ValueError("expected a ConfigMap or a JSON object")
    src = doc["data"] if isinstance(doc.get("data"), dict) else doc
    has_linear, has_ladder = "linear" in src, "ladder" in src
    if not has_linear and not has_ladder:
        raise ValueError("no linear or ladder key found")
    mode = "linear" if has_linear else "ladder"
    cfg = dict(_inner(src[mode], mode))
    if has_linear and has_ladder:
        cfg["_note"] = "both linear and ladder are set; this tool reads linear (which one the autoscaler uses is not checked)"
    return mode, cfg


def lint(mode, cfg):
    f = []
    if mode == "linear":
        has_ratio = False
        for key in ("coresPerReplica", "nodesPerReplica"):
            if key in cfg:
                has_ratio = True
                if not _num(cfg[key]) or cfg[key] <= 0:
                    f.append(Finding("error", "bad-value", f"{key} must be a number above 0, got {cfg[key]!r}"))
        if not has_ratio:
            f.append(Finding("error", "no-ratio", "set coresPerReplica or nodesPerReplica, otherwise nothing drives the count"))
        for k in cfg:
            if k not in LINEAR_KEYS and not k.startswith("_"):
                f.append(Finding("warn", "unknown-key", f"{k} is not a key this tool knows (typo?)"))
        mn, mx = cfg.get("min"), cfg.get("max")
        if not _num(mn) or mn < 2:
            f.append(Finding("warn", "min-below-two", "min is missing or below 2: one DNS pod is a single point of failure (the AKS page recommends two)"))
        if _num(mn) and _num(mx) and mx < mn:
            f.append(Finding("error", "max-below-min", f"max {mx} is below min {mn}"))
        return f
    tables = [k for k in ("coresToReplicas", "nodesToReplicas") if k in cfg]
    if not tables:
        f.append(Finding("error", "no-ratio", "set coresToReplicas or nodesToReplicas"))
    for name in tables:
        t = cfg[name]
        if not isinstance(t, list) or not t:
            f.append(Finding("error", "bad-value", f"{name} must be a list of [threshold, replicas]"))
            continue
        if any(not (isinstance(e, list) and len(e) == 2 and all(_num(x) for x in e)) for e in t):
            f.append(Finding("error", "bad-value", f"{name}: every entry must be [threshold, replicas]"))
            continue
        th = [e[0] for e in t]
        if any(b <= a for a, b in zip(th, th[1:])):
            f.append(Finding("error", "not-increasing", f"{name}: thresholds must go up one by one"))
        elif any(b[1] < a[1] for a, b in zip(t, t[1:])):
            f.append(Finding("warn", "replicas-drop", f"{name}: replicas go down as the cluster grows"))
        if t[0][1] < 2:
            f.append(Finding("warn", "min-below-two", f"{name}: the first step gives fewer than 2 replicas"))
        if t[0][0] > 1:
            f.append(Finding("warn", "ladder-gap", f"{name}: below {t[0][0]} no step applies (what happens then was not checked)"))
    return f


def table(mode, cfg, cores_per_node, sizes):
    return [{"nodes": n, "cores": n * cores_per_node, "replicas": replicas(mode, cfg, n, n * cores_per_node)} for n in sizes]


def main(argv, out=None):
    out = out or sys.stdout
    args = list(argv)
    sizes, cpn = DEFAULT_SIZES, 4
    try:
        if "--nodes" in args:
            i = args.index("--nodes")
            sizes = [int(x) for x in args[i + 1].split(",")]
            del args[i:i + 2]
        if "--cores-per-node" in args:
            i = args.index("--cores-per-node")
            cpn = int(args[i + 1])
            del args[i:i + 2]
    except (IndexError, ValueError):
        print("--nodes needs a comma list of whole numbers and --cores-per-node a whole number", file=out)
        return 2
    if len(args) != 1:
        print("usage: dns_scale.py FILE [--nodes 1,10,100] [--cores-per-node 4]", file=out)
        return 2
    try:
        with open(args[0], encoding="utf-8") as fh:
            mode, cfg = parse_configmap(fh.read())
    except OSError as e:
        print(f"{args[0]}: cannot read: {e.strerror}", file=out)
        return 2
    except (ValueError, yaml.YAMLError) as e:
        print(f"{args[0]}: {e}", file=out)
        return 2
    findings = lint(mode, cfg)
    if cfg.get("_note"):
        print(f"note: {cfg['_note']}", file=out)
    for x in findings:
        print(f"{x.level} {x.code}: {x.message}", file=out)
    print(f"mode: {mode}; cores per node assumed {cpn}", file=out)
    print("nodes  cores  replicas", file=out)
    for r in table(mode, cfg, cpn, sizes):
        print(f"{r['nodes']:5d}  {r['cores']:5d}  {r['replicas']:8d}", file=out)
    errors = sum(x.level == "error" for x in findings)
    print(f"{errors} errors, {len(findings) - errors} warnings", file=out)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
