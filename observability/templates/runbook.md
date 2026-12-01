# Runbook: <AlertName>

Status: template. Copy to `observability/runbooks/<alert-family>.md`. Every alert's `runbook` annotation must point at a real file (the rule tests check the annotation exists).

**What it means:** one sentence a tired person can act on. Who is affected, how badly.

**First checks (5 minutes):**
1. The single most likely cause, with the exact command.
2. The second most likely cause, with the exact command.
3. What changed recently (release, config, infra), with the exact command.

**Fixes:**
- Cause A: exact command or link to the procedure.
- Cause B: exact command or link.

**Escalate:** when, to whom (role, not person), with what evidence.

**After:** incident write-up from `observability/templates/incident.md`. Update this runbook with anything you had to work out.
