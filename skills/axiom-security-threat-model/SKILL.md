---
name: axiom-security-threat-model
title: Security Threat Model
description: >
  Security Threat Model workflow for all. Use when security threat model tasks
  arise in all projects.
version: 1.2.1
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu]

axiom:
  dotted_name: axiom.all.security.threat.model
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
# Axiom Security Threat Model

A threat model is a decision document, not a diagram: it names what is
trusted, what crosses a boundary, what can go wrong at each crossing, and
which control answers each threat with evidence.

## Purpose
Turn an architecture into a ranked, testable set of threats and controls, so
the team knows where an attacker would go first and what stops them. The
output supports review and verification planning; it is not certification.

## When to Use
- A product, interface, cloud connection, RPC endpoint, or update channel is
  designed or changed.
- A remote configuration or management surface is added.
- Credentials, keys, or certificates enter the design.
- A security review asks "where would the next attack come from?"
- An OTA/update path is introduced or modified.

## When Not to Use
- As certification proof.
- As a substitute for hardware secure-boot verification.
- For purely functional defect analysis.

## Required Inputs
- Architecture and data-flow description.
- Interface inventory: network, BLE, USB, UART, debug, update, physical.
- Asset list: firmware, keys, credentials, user data, control authority.
- Attacker assumptions: capability levels considered.
- Deployment context.

## Optional Inputs
- Prior threat models, penetration-test results, SBOM/CVE data, update
  architecture.

## Prerequisites
- Base skills loaded; the system boundary agreed with the owner.

## Execution Workflow
1. Normalize the request and agree the boundary.
2. List assets and what an attacker gains from each.
3. Draw trust boundaries: every transition from a less trusted to a more
   trusted zone.
4. Enumerate interfaces and entry points, including remote configuration/RPC
   surfaces and the update channel.
5. For each crossing, enumerate threats (spoofing, tampering, repudiation,
   information disclosure, denial of service, elevation of privilege), plus
   update-channel threats and credential exposure.
6. Rank by impact x exposure; coordinate safety-impacting threats with the
   safety analysis.
7. Map each threat to a control. A threat with no control is an accepted risk
   with owner and expiry.
8. Derive the verification method per control (test, fuzz, review, hardware
   evidence).
9. Record residual risk, open questions, and status per control.
10. Review with the owner; re-run when an interface or the update channel
    changes.

Threat record -- one row per threat:

| Field | Content |
|---|---|
| ID | T-<nnn> |
| Asset | What is attacked |
| Boundary crossed | From zone A to zone B |
| Threat | What the attacker does |
| Impact | Safety, security, business |
| Exposure | Local, adjacent, remote |
| Control | Rule id or control name |
| Verification | How it is proven |
| Status | open / controlled / accepted / unverified |

Control-to-threat map -- minimum set for a connected, updateable product:

| Threat | Control family | Verification |
|---|---|---|
| Forged firmware | Whole-image signature + hardware root of trust | Tampered image rejected on a unit |
| Downgrade to a vulnerable image | One-way version counter + upgrade-only | Lower-version image rejected |
| Update-channel interception | TLS with certificate validation + signature after transport | Interception attempt fails; unsigned image rejected |
| Interrupted update | Dual-slot atomic swap + test-then-confirm | Power-loss matrix |
| Signing-key theft | Key custody: HSM or offline; build agent holds no private key | Ceremony record; jig logs unit ids only |
| Credential readout via debug | Readout protection + debug lock | Readback attempt fails after provisioning |
| Credential in image or log | Secret scan, log review, provisioning via settings/manufacturing | Scan clean; no secret in a log |
| Remote configuration abuse | Authentication and authorization per command, least privilege, rate limits | Unauthorized command rejected |

## Tool Invocations
- run_skill dry-run first; validate_skill gates release.

## Decision Rules
- Trust boundary with no threat list: the model is incomplete.
- Remotely reachable and safety-impacting: highest priority.
- Control that assumes no physical access: say so explicitly.
- Control that cannot be verified: status UNVERIFIED, never MITIGATED.
- Update channel answered only with "TLS": reject; transport integrity is not
  image authenticity.
- Credential stored in plain NVS or source: not a control; remediate first.
- Pre-shared key in production: development posture, not an identity control.

## Workflow
As Execution Workflow above.

## Deliverables
- Threat model document: assets, boundaries, threat table, control map,
  residual risk, open questions.
- Verification plan per control.

## Acceptance Criteria
- Every interface and boundary has threats.
- Every threat has a control or an accepted risk with owner and expiry.
- Every control has a verification method and a status.
- No normative text copied.

## Acceptance
- Same gates, machine-checkable.

## Validation Procedure
- validate_skills + checklist + human gate.

## Common Failure Modes
- A diagram with no threats.
- Threats with no controls.
- Controls not mapped to threats.
- "TLS" as the whole update-channel answer.
- Credential exposure ignored because the device "has secure boot".
- One boundary around the entire device, so nothing ever crosses anything.
- A model written once and never updated when the RPC surface or update
  channel changes.

## Guardrails
- No secrets, shell, or network in generated artifacts; never claim
  compliance.
- Store identifiers and project interpretations only; never reproduce
  standards text.
- Never lower a threat rating to close a review.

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
| security-threat-model-interfaces | Project rule (no external standard cited) | HIGH |
| security-threat-model-severity | Project rule (no external standard cited) | MEDIUM |
| security-threat-model-controls | Project rule (no external standard cited) | HIGH |
| security-threat-model-verification-ref | Project rule (no external standard cited) | MEDIUM |
| security-threat-model-trust-boundaries | Project rule (no external standard cited) | HIGH |
| security-threat-model-update-channel | Project rule (no external standard cited) | HIGH |
| security-threat-model-credential-exposure | Project rule (no external standard cited) | HIGH |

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
| security-threat-model-interfaces | HIGH |
| security-threat-model-severity | MEDIUM |
| security-threat-model-controls | HIGH |
| security-threat-model-verification-ref | MEDIUM |
| security-threat-model-trust-boundaries | HIGH |
| security-threat-model-update-channel | HIGH |
| security-threat-model-credential-exposure | HIGH |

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
