#!/usr/bin/env python3
"""Check a kubelet eviction setup and work out how much memory is left for pods.

Reads a KubeletConfiguration file (YAML) or the JSON from the kubelet's configz endpoint. It reads text only. It never starts a kubelet, so
whether a real kubelet accepts the file is NOT tested here.

Checks (level, code):
  error soft-no-grace   an evictionSoft signal with no evictionSoftGracePeriod (the kubelet is said to refuse this; from memory, not checked)
  error no-room         reservations plus the hard threshold use up the whole node
  error bad-value / bad-shape
  warn  grace-no-soft   a grace period for a signal that has no soft threshold
  warn  unknown-signal  a signal name this tool does not know (a typo is the usual cause)
  warn  hard-off        a hard memory threshold of zero: the Linux OOM killer decides, not the kubelet
  warn  soft-below-hard a soft threshold that is not above the hard one, so it can never act first
  warn  no-reserved / no-system-reserved / no-kube-reserved   nothing set aside for the system or the kubelet

Allocatable memory = capacity - kubeReserved - systemReserved - hard eviction threshold. That formula is the documented node allocatable one
(from memory, page not opened). When no hard memory threshold is set it assumes 100Mi, which is the upstream default from memory, not checked.

Run:  python3 evict_cfg.py FILE [--memory 16Gi]       exit 0 no errors, 1 an error, 2 bad usage.
"""
import json
import re
import sys
from dataclasses import dataclass

import yaml

MI = 1024 ** 2
DEFAULT_HARD_MEMORY = 100 * MI
SIGNALS = {"memory.available", "nodefs.available", "nodefs.inodesFree", "imagefs.available", "imagefs.inodesFree", "pid.available",
           "containerfs.available", "containerfs.inodesFree"}
QTY = re.compile(r"^(\d+(?:\.\d+)?)(Ki|Mi|Gi|Ti|Pi|k|M|G|T|P)?$")
MULT = {None: 1, "Ki": 1024, "Mi": 1024 ** 2, "Gi": 1024 ** 3, "Ti": 1024 ** 4, "Pi": 1024 ** 5,
        "k": 1000, "M": 1000 ** 2, "G": 1000 ** 3, "T": 1000 ** 4, "P": 1000 ** 5}
GO_DURATION = re.compile(r"^(?:\d+(?:\.\d+)?(?:ns|us|ms|s|m|h))+$")


@dataclass
class Finding:
    level: str
    code: str
    message: str


def parse_quantity(text):
    m = QTY.match(str(text).strip())
    if not m:
        raise ValueError(f"not a quantity: {text!r}")
    return int(float(m.group(1)) * MULT[m.group(2)])


def parse_threshold(text):
    t = str(text).strip()
    if t.endswith("%"):
        try:
            v = float(t[:-1])
        except ValueError:
            raise ValueError(f"not a percentage: {text!r}") from None
        if not 0 < v <= 100:
            raise ValueError(f"percentage out of range: {text!r}")
        return ("pct", v / 100)
    return ("abs", parse_quantity(t))


def _threshold_bytes(parsed, capacity):
    kind, v = parsed
    if kind == "abs":
        return v
    return int(v * capacity) if capacity else None


def _mapping(cfg, key, found):
    v = cfg.get(key)
    if v is None:
        return {}
    if not isinstance(v, dict):
        found.append(Finding("error", "bad-shape", f"{key} must be a map of signal to value"))
        return {}
    return v


def check(cfg, memory_bytes=None):
    found = []
    hard = _mapping(cfg, "evictionHard", found)
    soft = _mapping(cfg, "evictionSoft", found)
    grace = _mapping(cfg, "evictionSoftGracePeriod", found)
    parsed = {"hard": {}, "soft": {}}
    for label, block, store in (("evictionHard", hard, "hard"), ("evictionSoft", soft, "soft")):
        for sig, val in block.items():
            if sig not in SIGNALS:
                found.append(Finding("warn", "unknown-signal", f"{label}: {sig} is not a signal this tool knows (typo?)"))
            try:
                parsed[store][sig] = parse_threshold(val)
            except ValueError as e:
                found.append(Finding("error", "bad-value", f"{label}.{sig}: {e}"))
    for sig, val in grace.items():
        if not GO_DURATION.match(str(val).strip()):
            found.append(Finding("error", "bad-value", f"evictionSoftGracePeriod.{sig}: {val!r} is not a duration such as 1m30s"))
    for sig in soft:
        if sig not in grace:
            found.append(Finding("error", "soft-no-grace", f"evictionSoft.{sig} has no evictionSoftGracePeriod.{sig}"))
    for sig in grace:
        if sig not in soft:
            found.append(Finding("warn", "grace-no-soft", f"evictionSoftGracePeriod.{sig} has no evictionSoft.{sig}, so it does nothing"))
    h = parsed["hard"].get("memory.available")
    if h == ("abs", 0):
        found.append(Finding("warn", "hard-off", "hard memory threshold is 0: the OOM killer decides, not the kubelet"))
    for sig, s in parsed["soft"].items():
        hv = parsed["hard"].get(sig)
        if not hv:
            continue
        cap = memory_bytes if sig == "memory.available" else None
        if s[0] == hv[0]:
            sb, hb = s[1], hv[1]
        else:
            sb, hb = _threshold_bytes(s, cap), _threshold_bytes(hv, cap)
            if sb is None or hb is None:
                continue
        if sb <= hb:
            found.append(Finding("warn", "soft-below-hard", f"{sig}: soft threshold is not above the hard one, so it never acts first"))
    kube, sysr = cfg.get("kubeReserved") or {}, cfg.get("systemReserved") or {}
    if not kube and not sysr:
        found.append(Finding("warn", "no-reserved", "no kubeReserved or systemReserved: nothing is set aside for the kubelet, the runtime or sshd"))
    elif not sysr:
        found.append(Finding("warn", "no-system-reserved", "no systemReserved: nothing is set aside for the OS"))
    elif not kube:
        found.append(Finding("warn", "no-kube-reserved", "no kubeReserved: nothing is set aside for the kubelet and runtime"))
    for label, block in (("kubeReserved", kube), ("systemReserved", sysr)):
        for key in ("memory", "ephemeral-storage"):
            if key in block:
                try:
                    parse_quantity(block[key])
                except ValueError as e:
                    found.append(Finding("error", "bad-value", f"{label}.{key}: {e}"))
    if memory_bytes and not any(f.code == "bad-value" for f in found):
        if _raw_allocatable(cfg, memory_bytes) <= 0:
            found.append(Finding("error", "no-room", "reservations plus the hard threshold use all of the node's memory"))
    return found


def _reserved(cfg, key):
    try:
        return parse_quantity((cfg.get(key) or {}).get("memory", "0"))
    except ValueError:
        return 0


def _eviction_bytes(cfg, capacity):
    hard = cfg.get("evictionHard") or {}
    if isinstance(hard, dict) and "memory.available" in hard:
        try:
            b = _threshold_bytes(parse_threshold(hard["memory.available"]), capacity)
            return (b or 0), "config"
        except ValueError:
            pass
    return DEFAULT_HARD_MEMORY, "assumed default, not checked"


def _raw_allocatable(cfg, capacity):
    ev, _ = _eviction_bytes(cfg, capacity)
    return capacity - _reserved(cfg, "kubeReserved") - _reserved(cfg, "systemReserved") - ev


def allocatable(cfg, memory_bytes):
    ev, source = _eviction_bytes(cfg, memory_bytes)
    kube, sysr = _reserved(cfg, "kubeReserved"), _reserved(cfg, "systemReserved")
    raw = memory_bytes - kube - sysr - ev
    return {"capacity": memory_bytes, "kube": kube, "system": sysr, "eviction": ev, "hard_source": source, "allocatable": max(0, raw)}


def load_config(text):
    if not text.strip():
        raise ValueError("empty file")
    doc = yaml.safe_load(text)
    if not isinstance(doc, dict):
        raise ValueError("expected a KubeletConfiguration map")
    if isinstance(doc.get("kubeletconfig"), dict):
        return doc["kubeletconfig"]
    return doc


def _fmt(b):
    return f"{b / MI:,.0f}Mi"


def main(argv, out=None):
    out = out or sys.stdout
    args = list(argv)
    memory = None
    if "--memory" in args:
        i = args.index("--memory")
        try:
            memory = parse_quantity(args[i + 1])
        except (IndexError, ValueError):
            print("--memory needs a quantity such as 16Gi", file=out)
            return 2
        del args[i:i + 2]
    if len(args) != 1:
        print("usage: evict_cfg.py FILE [--memory 16Gi]", file=out)
        return 2
    try:
        with open(args[0], encoding="utf-8") as fh:
            cfg = load_config(fh.read())
    except OSError as e:
        print(f"{args[0]}: cannot read: {e.strerror}", file=out)
        return 2
    except (ValueError, yaml.YAMLError, json.JSONDecodeError) as e:
        print(f"{args[0]}: {e}", file=out)
        return 2
    findings = check(cfg, memory)
    for f in findings:
        print(f"{f.level} {f.code}: {f.message}", file=out)
    if memory:
        a = allocatable(cfg, memory)
        print(f"memory capacity {_fmt(a['capacity'])} - kubeReserved {_fmt(a['kube'])} - systemReserved {_fmt(a['system'])} "
              f"- hard eviction {_fmt(a['eviction'])} ({a['hard_source']}) = allocatable {_fmt(a['allocatable'])}", file=out)
    errors = sum(f.level == "error" for f in findings)
    print(f"{errors} errors, {len(findings) - errors} warnings", file=out)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
