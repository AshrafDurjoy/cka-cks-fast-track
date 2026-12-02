# Agent sandbox: running untrusted, agent-written code safely

Status: not run (unit, integration and performance tests run on the build laptop).
Free on M1: yes if gVisor runs in the Colima VM (gVisor supports ARM64 and Linux 5.6+, snippet, not checked on Colima). Namespace: `agent-sandbox`.

## Why

AI labs, banks and platform teams now run code that a model wrote. That needs a stronger wall than a normal container. This is also a CKS topic (runtime sandboxes) and ties to `ai-infra/mcp` (what agents may call) and `ai-infra/aiops` (what agents may do).

## Steps

1. **The rules.** Read `check_sandbox.py`: gVisor or Kata runtime, no service account token, no host access, non-root, read-only root, drop ALL, limits, default-deny egress. Run it on `examples/bad-sandbox.yaml` and read every finding.
2. **Install.** Pin `versions.env`, then `./install.sh`: gVisor binaries into each kind node (checksums verified), a `runsc` containerd runtime, and the Agent Sandbox controller.
3. **Prove the wall.** `./verify.sh`: dmesg shows gVisor, no token, DNS works, the internet does not.
4. **Use the API.** `manifests/20-sandbox.yaml` defines a SandboxTemplate, a SandboxWarmPool of 2 (fast start for agents) and a SandboxClaim. `tests/e2e.sh` runs Python in a pooled sandbox.
5. **Allow one host.** Plain NetworkPolicy has no FQDN rules. On Cilium, a CiliumNetworkPolicy with `toFQDNs` (for example a package mirror) is the production answer; AWS ai-on-eks pairs Agent Sandbox with Cilium FQDN filtering (snippet).
6. **Explain it.** Acceptance item 4 out loud. Add: Kata (a micro VM) is a stronger wall than gVisor (a user-space kernel) with a bigger start cost; pick per risk.

## Cloud Foundation tie-back

Same layers as an untrusted workload account: a hard boundary (separate account here, separate kernel there), no standing credentials, egress only through an allow-listed proxy, and limits so one tenant cannot starve the rest.

## Tests

See `acceptance.md` for the six-level map.

## Sources

- Agent Sandbox quickstart (agent-sandbox.sigs.k8s.io, opened in sweep cycle 40): resource kinds, SandboxWarmPool fields, controller namespace and label, kind as the default cluster.
- gVisor install docs (ARM64, Linux 5.6+), GKE Agent Sandbox page, AWS ai-on-eks Agent Sandbox page with Cilium FQDN: snippets in sweep cycles 22 and 40, not opened.
- SandboxTemplate and SandboxClaim field names, gVisor download URLs, containerd config and dmesg banner: from memory, not checked.
