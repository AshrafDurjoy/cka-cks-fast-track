"""Read-only kubectl for an LLM agent: the model proposes a command, this decides and runs it.
Status: not run (no cluster here). Stdlib only.

Defence in depth: this allow-list, plus a ServiceAccount whose ClusterRole can only get, list and
watch (deploy.yaml), so a bug here still cannot write. Never give the agent your own kubeconfig.
"""

import datetime
import json
import shlex
import subprocess

VERBS = {"get", "describe", "logs", "top", "events", "explain", "api-resources"}
BLOCKED_FLAGS = ("--kubeconfig", "--as", "--as-group", "--token", "--server", "--context", "--user",
                 "--raw", "--insecure-skip-tls-verify")
META = set(";|&$`<>\\\n")
MAX_OUTPUT = 8000


def check(cmd):
    """Return (argv, None) when allowed, or (None, reason)."""
    if any(c in META for c in cmd):
        return None, "shell characters are not allowed"
    try:
        argv = shlex.split(cmd)
    except ValueError as exc:
        return None, f"cannot parse: {exc}"
    if argv and argv[0] == "kubectl":
        argv = argv[1:]
    if not argv or argv[0] not in VERBS:
        return None, f"verb not allowed: {argv[0] if argv else ''}"
    for a in argv[1:]:
        if a.split("=", 1)[0] in BLOCKED_FLAGS:
            return None, f"flag not allowed: {a.split('=', 1)[0]}"
        if any(part.split("/", 1)[0] in ("secret", "secrets") for part in a.lower().split(",")):
            return None, "secrets are not readable by the agent"
    return ["kubectl"] + argv, None


def subprocess_runner(argv, timeout):
    p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
    return p.stdout + p.stderr


def run(cmd, runner=subprocess_runner, audit=print, timeout=20):
    argv, reason = check(cmd)
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    if argv is None:
        audit(json.dumps({"ts": stamp, "cmd": cmd, "result": "refused", "reason": reason}))
        return {"allowed": False, "output": f"refused: {reason}"}
    audit(json.dumps({"ts": stamp, "cmd": cmd, "result": "allowed"}))
    out = runner(argv, timeout)
    if len(out) > MAX_OUTPUT:
        out = out[:MAX_OUTPUT] + f"\n[truncated {len(out) - MAX_OUTPUT} characters]"
    return {"allowed": True, "output": out}


if __name__ == "__main__":
    import sys
    print(run(" ".join(sys.argv[1:]))["output"])
