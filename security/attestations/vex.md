# VEX: saying which CVEs actually affect you

Status: not run. Format details from memory of OpenVEX 0.2 (not checked).

A scanner lists every CVE in every package in the image. Many do not affect you: the vulnerable function is never called, or the package is present but not used at runtime. VEX (Vulnerability Exploitability eXchange) is a signed statement per CVE: affected, not affected (with a reason), fixed, or under investigation. Scanners such as Trivy can read VEX and hide the CVEs you have justified, so the gate blocks on what matters.

## Example statement

```json
{
  "@context": "https://openvex.dev/ns/v0.2.0",
  "@id": "https://github.com/AshrafDurjoy/cka-cks-fast-track/vex/demo-web-2026-12-01",
  "author": "AshrafDurjoy",
  "timestamp": "2026-12-01T18:00:00Z",
  "version": 1,
  "statements": [
    {
      "vulnerability": {"name": "CVE-2026-00000"},
      "products": [{"@id": "pkg:oci/demo-web@sha256:<digest>"}],
      "status": "not_affected",
      "justification": "vulnerable_code_not_in_execute_path",
      "impact_statement": "The image serves static files; the affected parser is never loaded."
    }
  ]
}
```

## How it fits the pipeline

| Step | Tool | Output |
| --- | --- | --- |
| Find | Trivy scan of the image | All CVEs |
| Decide | An engineer reviews each high or critical one | A VEX statement with a justification |
| Record | `cosign attest --type openvex --predicate vex.json <image@digest>` (type name not checked) | VEX attached to the image |
| Gate | `trivy image --vex vex.json <image>` in CI | Fails only on CVEs still affected |
| Audit | Statements are signed and versioned | Evidence for auditors of why a CVE was accepted |

Rule: a "not affected" statement needs a named reviewer, a reason from the standard list, and an expiry review date. Otherwise VEX becomes a way to hide findings.
