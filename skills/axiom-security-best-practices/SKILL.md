---
name: axiom-security-best-practices
title: Security Best Practices
description: >
  Security Best Practices workflow for all. Use when security best practices
  tasks arise in all projects.
version: 1.2.1
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu]

axiom:
  dotted_name: axiom.all.security.best.practices
  domain: all
  maturity: experimental

  related_skills: []

  lifecycle: [discover, plan, implement, verify, evidence]
  standards: []
  artifact_types: [report, manifest]
  mcp_tools: []

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [repository path, objective, constraints]
  outputs: [run report, run manifest]
  required_tools: []
  optional_tools: []
---
# Axiom Security Best Practices

Secure-by-default habits for embedded products: credentials, secrets, input
handling, least privilege, logging, and dependency hygiene -- each backed by
the evidence that shows it is actually in place.

## Purpose
Give everyday engineering work a practical security baseline, so a review can
answer "is this shippable?" with findings, evidence, and accepted risks
instead of opinions. The output is a reviewable record, not a certification.

## When to Use
- A feature or product handles credentials, keys, certificates, tokens, or
  personal data.
- A network, USB, BLE, serial, debug, or update surface is added or changed.
- A secret, key, or certificate appears anywhere in the repository or device
  image.
- A cloud-connected device needs a credential posture decision (development
  vs production).
- A dependency, SBOM, or configuration change needs a security review.
- A release asks for "security sign-off" and nobody can point at evidence.

## When Not to Use
- As certification proof: this skill produces evidence, not a certificate.
- As a substitute for the dedicated threat-model, bootloader, or
  firmware-update skills.
- For functional-safety analysis; coordinate with the safety skill instead.

## Required Inputs
- Repository path and target files.
- Deployment context (cloud, on-prem, vehicle, industrial) and product stage.
- Credential/key inventory, or access to where it is recorded.
- Objective and constraints (schedule, platform, certifications targeted).

## Optional Inputs
- Prior reports and manifests.
- Threat model, SBOM, dependency lockfiles.
- Manufacturing/provisioning description.

## Prerequisites
- Base skills loaded; architecture and data-flow description available; a
  threat model if one exists.

## Execution Workflow
1. Normalize the request: what is reviewed, for which product stage.
2. Inventory assets: credentials, keys, tokens, certificates, personal data.
3. Draw data flows and trust boundaries; every boundary crossing is a review
   point.
4. Classify each secret: created where, stored where, used where, rotated how,
   logged where.
5. Decide credential posture (see Decision Rules).
6. Review input handling at each boundary: length, type, range, encoding, and
   failure behavior.
7. Review least privilege: what each component can reach, and why.
8. Review logging: what is logged, where logs go, what must never be logged.
9. Review dependencies: version source, known CVEs, lockfile, update path.
10. Verify: secret scan, static analysis, dependency audit, on-device readback
    for provisioning claims.
11. Trace each finding to a rule id, assign severity, and record evidence
    (tool, version, scope, date).
12. Summarize: fixed, accepted with expiry, open.

## Tool Invocations
- run_skill dry-run first; validate_skill gates release.
- Secret scanning, static analysis, dependency audit, and SBOM generation
  produce evidence: record tool, version, scope, and date. A clean run is
  evidence of a clean run, not proof of absence.

## Decision Rules
- Secret in source, image, plaintext NVS, or a log: stop and remediate before
  accepting any other finding.
- Pre-shared key: development and demos only. Production uses certificate-
  based identity.
- Provisioning: through the settings subsystem or a manufacturing flow, never
  a baked-in default.
- Key on device: secure element, TEE, or fused digest; never plain flash.
- Cloud connection: the server is authenticated (certificate validation) and
  the device is authenticated (client certificate); model both directions.
- Finding accepted instead of fixed: record risk, owner, and expiry date.
- Control not verified on hardware: mark UNVERIFIED, never PASS.

## Workflow
As Execution Workflow above.

## Deliverables
- Security review report: findings by severity, each mapped to a rule id.
- Credential inventory: type, storage, owner, rotation, provisioning path.
- Evidence index: tool, version, scope, date, result.
- Risk acceptances with owner and expiry.

## Acceptance Criteria
- No secret in source, image, NVS, or logs.
- Every external input validated at its boundary.
- Credential posture appropriate to the deployment stage.
- Findings triaged; accepted risks carry owner and expiry.
- Traceability from finding to rule id to evidence is complete.

## Acceptance
- Same gates, machine-checkable.

## Validation Procedure
- validate_skills + checklist + human gate; secret scan clean, dependency
  audit recorded, on-device readback for provisioning claims.

## Common Failure Modes
- A sample/default key reaches a production build.
- A pre-shared key in production "for now".
- A secret in a gitignored config file that still ships in the image.
- Validation in the application but not in the parser or bootloader.
- A debug log line that prints the token and is never removed.
- A clean scanner run treated as proof of absence.
- An accepted risk with no expiry, re-reviewed forever.

## Guardrails
- No secrets, shell, or network in generated artifacts; never claim
  compliance.
- Never paste a real secret into a report: record location and a fingerprint.
- Never weaken a control to make a test pass.

## References
- Standard identifiers only: EU Cyber Resilience Act (CRA), UNECE R155,
  UNECE R156, IEC 62443 series. No normative text is reproduced.

## Copyright-safe standards references

No normative text from any standard is reproduced here. Only rule identifiers,
clause numbers, applicability metadata, and project-authored interpretations
are stored; verification is against the cited edition.

### Rule ID -> clause map

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| security-bp-least-privilege | Project rule (no external standard cited) | MEDIUM |
| security-bp-secret-handling | Project rule (no external standard cited) | HIGH |
| security-bp-dependency-review | Project rule (no external standard cited) | MEDIUM |
| security-bp-input-validation | Project rule (no external standard cited) | HIGH |
| security-bp-logging | Project rule (no external standard cited) | MEDIUM |
| security-bp-credential-posture | Project rule (no external standard cited) | HIGH |
| security-bp-secret-storage | Project rule (no external standard cited) | HIGH |
| security-bp-risk-acceptance | Project rule (no external standard cited) | MEDIUM |

## Impact tiers

| Impact tier | Meaning | Typical handling |
|---|---|---|
| CRITICAL | Safety/security-critical; release blocker; core/evidence zone | Human approval required; no autonomous AI action |
| HIGH | Major correctness or compliance impact | Reviewed change; evidence required |
| MEDIUM | Moderate impact | Standard review |
| LOW | Minor or advisory | Batched review acceptable |

### Rule impact assignments

| Rule ID | Impact tier |
|---|---|
| security-bp-least-privilege | MEDIUM |
| security-bp-secret-handling | HIGH |
| security-bp-dependency-review | MEDIUM |
| security-bp-input-validation | HIGH |
| security-bp-logging | MEDIUM |
| security-bp-credential-posture | HIGH |
| security-bp-secret-storage | HIGH |
| security-bp-risk-acceptance | MEDIUM |

## Deviation management

Any deviation from a rule or standard in this skill must be recorded as a
first-class artifact (not a code comment) with all of the following:

- Rule ID
- Reason
- File / location
- Approver
- Date

Deviations against CRITICAL rules require a safety/security lead approval and
an impact assessment. Store deviation records under the project evidence or
change-control location and link them in the traceability matrix.

## Builder + reviewer pairing

Where this skill produces an artifact, pair it with an independent confirmation review before acceptance; reviewers do not modify the artifact. No single dedicated reviewer skill is assigned in the catalog for this legacy skill, so use the domain review skill or a human reviewer.

## Three-zone autonomy

Autonomy is zoned by risk; the V&V boundary is the automation boundary.

- Core / evidence zone (AI no access, human accountable): certified or
  qualified artifacts, evidence records, safety/security-critical code, and
  release baselines. AI must not read or write here without an explicit
  human-approved change request.
- Gray zone (AI assistant + HITL): AI plans and drafts; a human decides and
  approves each step. Architecture, requirements, tests with safety impact, and
  verification-affecting configuration live here.
- Non-critical zone (AI unrestricted): documentation, examples, scaffolding,
  low-risk refactors, and tooling glue.

This skill's outputs are treated as gray-zone by default; AI may draft but a
human approves. AI must never act autonomously in the core/evidence zone.
