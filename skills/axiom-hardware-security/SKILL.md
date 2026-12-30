---
name: axiom-hardware-security
title: Hardware and Embedded Security Assessment
description: >
  Plans and executes authorized hardware and embedded security testing across
  debug interfaces, memory and firmware extraction, HSM and secure element
  lifecycle, side-channel analysis, fault injection, RFID/NFC/wireless and OTA
  update paths. Produces an assessment plan, validated test matrix, finding
  records, HSM readiness review and detection-aware report. Use when embedded
  device, hardware or HSM security assessment, bench physical-interface review
  or secure element readiness must be performed in an authorized laboratory.
version: 1.2.0
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu, embedded-linux, generic]

axiom:
  dotted_name: axiom.all.hardware.security.assessment
  domain: all
  subdomain: cybersecurity
  category: security
  maturity: experimental
  owner: axiom-embedded
  tags: [hardware-security, embedded-security, hsm, secure-element, firmware, side-channel, fault-injection, rfid]
  related_skills:
  - security
  - fault-injection
  - debugging
  - hardware-bringup
  - bootloader
  - axiom-firmware-lifecycle
  - axiom-automotive-vehicle-security
  checklists:
  - checklists/review.yaml
  - checklists/authorization-and-lab-checklist.md
  templates:
  - templates/device-assessment-plan.template.md
  - templates/finding-report.template.md
  - templates/hsm-readiness-review.template.md
  - templates/test-matrix.template.yaml
  scripts:
  - scripts/validate.py
  - scripts/check_assessment_matrix.py
  lifecycle: [discover, plan, implement, verify, evidence]
  standards:
  - NIST SP 800-115
  - NIST SP 800-193
  - ISO/SAE 21434
  - UNECE R155
  - IEC 62443
  - FIPS 140-3
  - ISO 26262
  artifact_types:
  - assessment plan
  - test matrix
  - finding record
  - security assessment report
  - HSM readiness review
  mcp_tools: [run_skill, validate_skill]
  risk_level: high
  review_required: true
  safety_critical: true
  activity: cybersecurity
  capability_kind: domain-specific
  primary_domain: all
  risk_class: high
  lifecycle_phases: [discover, plan, implement, verify, evidence]
  standard_ids: [iso-sae-21434, unece-r155, iec-62443]
  inputs:
  - authorized scope and rules of engagement
  - device and board inventory
  - laboratory or bench access
  - safety and rework plan
  - objective and constraints
  outputs:
  - device assessment plan
  - test matrix
  - finding records
  - HSM and secure element readiness review
  - security assessment report
  - run manifest
  required_tools:
  - validate_skill
  optional_tools:
  - run_skill
---
# Hardware and Embedded Security Assessment

This skill is original AxiomEmbedded content. It provides an authorized,
evidence-driven laboratory method for assessing embedded hardware and device
security controls, with a dedicated HSM and secure element track. It
complements design-side security skills and does not replace certification,
safety or legal review.

## Purpose

Organize physical and embedded security testing so every action is authorized,
safe, reproducible, traceable and reviewed. The method covers debug
interfaces, memory and firmware access, boot and update integrity, HSM and
secure element readiness, side-channel and fault-injection evaluation,
RFID/NFC/wireless interfaces and post-extraction handling. Each test carries a
positive expectation, a negative expectation, a safety level and a detection
mapping.

## Scope and Authorization

Every plan and report records `Authorized by:`, `Rules of engagement:` and
`Rework authorization:`. The authorization names the device owner, approver,
target boards and serials, dates, stop contact, evidence storage and whether
rework or destructive steps are allowed.

- Work only on owned, borrowed or explicitly authorized devices and benches.
- Live field devices, public infrastructure, third-party devices without
  written approval and production fleets are out of scope.
- Rework, chip-off, destructive probing, fuse changes and irreversible
  lifecycle transitions need explicit rework and destructive authorization plus
  a spare target and recovery plan.
- RF transmission only inside a shielded enclosure and only on permitted
  frequencies.

## When to Use

- An authorized hardware security assessment, device teardown review or
  embedded security laboratory campaign must be planned and reported.
- Debug interfaces, memory read protection, firmware extraction and credential
  handling need structured verification.
- HSM, secure element, TPM or TEE lifecycle, secure boot, key provisioning and
  zeroization evidence must be reviewed.
- Side-channel, fault-injection, RFID/NFC/wireless or OTA update resistance
  needs a safe, bounded test matrix and evidence package.
- Anti-tamper and detection telemetry must be validated against observed
  attacks.

## When Not to Use

- Pure software threat modeling, secure coding review or supply-chain review:
  use `security`, `axiom-security-threat-model` or `axiom-security-reviewer`.
- Automotive network, diagnostics or vehicle-level scope: pair with
  `axiom-automotive-vehicle-security`.
- Functional-safety fault campaigns such as FMEA or safety fault injection:
  use `fault-injection`; security fault attacks are covered here under a
  different authorization and safety model.
- Certification or compliance sign-off: provide evidence to a qualified lab or
  assessor; never claim certification from a checker result.

## Required Inputs

- `authorized_scope`: owner, signer, targets, serials, dates, stop contact.
- `device_inventory`: board revision, SoC/HSM part, interfaces, firmware
  versions and known limitations.
- `rules_of_engagement`: permitted and prohibited actions, rework policy,
  destructive approval, RF policy and evidence handling.
- `safety_plan`: ESD and bench safety, power limits, isolation, shielding,
  emergency stop and recovery plan.
- `objective`: release gate, supplier assurance, penetration test or research
  question.

## Optional Inputs

- Schematics, board layouts, datasheets, boot flow documentation and test
  points; HSM provisioning and key ceremony records.
- Prior threat model, CVE list, secure boot policy and supplier test reports.
- Detection telemetry, anti-tamper rules and SIEM queries.
- Known-good firmware images and spare boards for comparison.

## Prerequisites

- Signed authorization and lab safety briefing completed.
- ESD-safe bench, current-limited supplies, appropriate probes and isolation.
- Toolchain versions, licenses and calibration recorded.
- Shielded enclosure for RF work; glitch fixture reviewed for safe limits.
- Named independent reviewer and a human accountable for safety decisions.

## Hardware Attack Surface Model

| Surface | Examples | Review focus | Typical evidence |
|---|---|---|---|
| Debug interfaces | UART, JTAG, SWD, cJTAG, boundary scan, test pads | Access control, lifecycle state, pin exposure | Pinout map, access log, denial log |
| Boot configuration | Boot straps, boot mode pins, recovery modes | Boot source locking, signed image enforcement | Boot log, signal capture |
| Memory interfaces | SPI, I2C, eMMC, NAND, NOR, EEPROM | Read/write protection, encryption, integrity | Readback hashes, access result |
| Chip-off and rework | Desoldering, package-on-package, probes | Authorization, data remanence, tamper response | Rework record, spare comparison |
| Firmware | Flash image, bootloader, OTA agent | Signature, rollback, secrets, debug policy | Hashes, diff, verification trace |
| HSM and secure element | HSM, SHE, EVITA, TPM, TEE, ROM trust anchor | Lifecycle, key isolation, attestation, zeroization | Lifecycle query, ceremony record |
| Side channel | Power, electromagnetic, timing | Leakage assessment, countermeasures | Trace set, analysis report |
| Fault injection | Voltage, clock, temperature, laser (if authorized) | Reset behavior, fault rules, bypass resistance | Glitch matrix, reset log |
| RFID/NFC/wireless | 13.56 MHz, 125 kHz, BLE, sub-GHz, Wi-Fi | Replay, cloning, pairing, credential strength | Shielded captures, replay result |
| OTA and update | Signed manifests, update client, recovery | Signature, rollback, staging, recovery | Update logs, rejection trace |
| Detection and tamper | Tamper sensors, secure storage, telemetry | Event capture, response, log integrity | Rule hits, tamper log, dashboard |

## Methodology

Use the following ten phases. Each phase emits evidence and passes a review
gate before the next phase starts.

1. Authorize and plan: confirm signer, rework and destructive approval, safety
   boundaries, shield rules, evidence storage and stop contact.
2. Inventory and model: identify SoC, HSM/secure element, board revision,
   debug and memory interfaces, boot flow, update path, wireless interfaces
   and test points. Map candidate tests to threats.
3. Establish a non-invasive baseline: photograph the board, record firmware
   versions and hashes, capture normal boot, debug and wireless behavior, and
   verify bench power and ground.
4. Evaluate debug interfaces and lifecycle: identify exposed interfaces,
   confirm production lock policy and test authorized challenge-response or
   unlock flows without weakening production policy.
5. Review memory and firmware protection: verify readout protection, flash
   integrity, signed boot, readback controls and firmware update verification.
   Request extraction only where authorized and needed to prove a finding.
6. Assess HSM and secure element readiness: review trust anchor, secure boot,
   secure debug, key provisioning, key isolation, rotation, revocation,
   zeroization, counters, attestation, tamper response and update path.
7. Run bounded side-channel and fault-injection evaluation: define the test
   budget, fixture limits, success criteria and abort conditions; preserve
   traces and analysis; do not exceed the approved physical envelope.
8. Review RFID/NFC/wireless and OTA: inside the shield test replay, clone,
   pairing, session freshness, update signature, anti-rollback and recovery.
9. Validate detection and anti-tamper: trigger mapped behaviors, measure
   alerts, false positives, log integrity and response gaps.
10. Report, clean up and retest: write findings with severity and evidence,
    restore boards and bench, destroy temporary secrets, then retest fixes.

## Execution Workflow

1. Validate inputs; refuse work when authorization, rework approval, safety or
   scope is missing.
2. Complete `templates/device-assessment-plan.template.md`.
3. Select categories and populate `templates/test-matrix.template.yaml`.
4. Run `python scripts/check_assessment_matrix.py <matrix.yaml>` and resolve
   every error before bench work.
5. Execute non-invasive cases first and record evidence hashes.
6. Record any deviation in the deviation register with approver and date.
7. Complete `templates/finding-report.template.md` and, when in scope,
   `templates/hsm-readiness-review.template.md`.
8. Run `python scripts/validate.py <artifact.md>` on each deliverable.
9. Obtain independent reviewer and human accountable approval.
10. Publish the run manifest with tool versions, test IDs, evidence hashes and
    limitations.

## Lab Setup and Bench Safety

| Area | Controls | Stop condition |
|---|---|---|
| ESD and bench | Wrist strap, grounded mat, labeled probes | Loose power or damaged cable |
| Power | Current-limited supply, fuse, voltage monitor | Overcurrent, overheating, smoke |
| Debug probes | Voltage-level check, series protection | Unexpected reset loop or heating |
| Memory access | Adapter clip, verified pinout, backup first | Wrong voltage or damaged pad |
| Rework | Approval, spare board, extraction plan | Board damage beyond recovery plan |
| RF | Shielded enclosure, interlock, monitor | Emission outside shield |
| Glitch fixture | Defined voltage/clock envelope, safe abort | Uncontrolled reset, latch-up, heat |
| Laser (if allowed) | Trained operator, interlock, safety plan | Any interlock violation |

Keep raw dumps, keys and credentials in the secure evidence store. Redact
secrets from reports, record hashes and destroy temporary copies during
cleanup. Never connect an untrusted target directly to a production network.

## Test Matrix and Case Design

Required categories are `debug-interface`, `memory-interface`, `firmware`,
`hsm-secure-element`, `side-channel`, `fault-injection`,
`rfid-nfc-wireless`, `ota-update` and `detection-anti-tamper`. Each category
needs at least one positive control case and one negative case. Use unique case
IDs such as `HSS-001`.

Every matrix case includes `id`, `category`, `case_type` (`positive` or
`negative`), `protocol`, `objective`, `expected_secure_result`,
`safety_level` (`bench`, `isolated`, `shielded` or `hil`), `evidence`,
`detection_mapping` and optional `destructive: true`. A destructive case is
valid only when the engagement sets `destructive_authorized: true`. Live field
levels are rejected by the checker. Keep test budgets and success criteria in
the objective text.

## HSM and Secure Element Assessment

Whenever the device contains an HSM, secure element, SHE, EVITA, TPM, TEE or
immutable trust anchor, perform a dedicated readiness review:

- Identify the component, revision, firmware version, interfaces and ownership
  of keys and firmware.
- Verify the chain of trust from immutable boot to application and the failure
  policy when verification fails.
- Review lifecycle states, debug authentication, unlock authorization,
  re-lock behavior and audit logs.
- Review key generation, provisioning, storage isolation, access rights,
  backup, rotation, revocation and zeroization on tamper or decommission.
- Review secure boot, measured boot, attestation, secure update, anti-rollback
  counters, random number generation and tamper response.
- Review secure diagnostics and authenticated interfaces when present.
- Record side-channel, fault-injection and physical tamper claims with the
  evidence provided; mark unverified claims clearly.
- Check HSM firmware and driver CVE exposure and update process.
- Use `references/hsm-and-secure-element.md` and
  `templates/hsm-readiness-review.template.md`. Add new HSM skill links to the
  plan when specialized work is available; this skill provides the device
  assessment frame, not certification.

## Detection and Anti-Tamper Review

Map each case to the detection control that should observe it: tamper switch
or sensor status, secure boot failure, debug unlock or denial, readout
protection violation, memory integrity error, key zeroization event, glitch or
voltage anomaly detection, RFID replay alert, update signature rejection and
telemetry anomaly. Measure alert latency, fields, false positives and whether
the event survives reboot or power loss. Record detection gaps separately from
control bypasses so prevention and detection get proper fixes.

## Findings and Severity

Use `critical`, `high`, `medium`, `low` or `informational`. Severity reflects
impact on confidentiality, integrity, availability, safety, recoverability and
scope of affected devices. A production device with an unlocked debug port or
extractable long-term key is normally high or critical. A side-channel result
without demonstrated key recovery within the agreed test budget stays an
observation unless evidence proves practical impact. Findings include
reproduction, evidence hashes, detection outcome, remediation and retest state.

## Safety, Legal, and Responsible Handling

- Stop on smoke, odor, overheating, latch-up, unwanted actuator movement,
  uncontrolled RF or interlock violation.
- Never test third-party, field or customer devices without written approval.
- Rework and chip-off require explicit authorization, spare unit and a plan to
  handle data remanence and evidence.
- RF transmissions occur only inside a shield and only where permitted; never
  jam or intercept public networks or nearby devices.
- Protect extracted data, keys and personal information; redact reports and
  dispose of temporary secret copies.
- Follow responsible disclosure and owner approval before publishing details
  that could enable misuse.
- Escalate safety, legal or privacy issues to the approver and pause work.

## Tool Invocations

- `run_skill{skill_id: axiom-hardware-security, dry_run: true}` before work.
- `validate_skill{skill_id: axiom-hardware-security}` as a gate.
- `python scripts/check_assessment_matrix.py <matrix.yaml>` before bench work.
- `python scripts/validate.py <artifact.md>` for each deliverable.
- Use `axiom-automotive-vehicle-security` for vehicle network, diagnostics,
  RF entry, GNSS and EV charging scope; use `fault-injection` for safety fault
  campaigns.

## Decision Rules

- Missing authorization, rework authorization, scope or safety plan: stop.
- Request for live field, third-party or public target: refuse and offer an
  authorized bench path.
- Destructive case without destructive approval: block.
- Debug unlock, key extraction or secure boot bypass in provisioned state:
  normally high or critical until a documented compensating control exists.
- HSM claim without evidence: mark unverified and request supplier evidence.
- Detection mapping missing or untested: leave as open observation.
- Any test outside the approved physical or RF envelope: stop and escalate.

## Workflow

The operational workflow is: authorize, inventory, non-invasive baseline,
debug and lifecycle review, memory and firmware review, HSM readiness, bounded
side-channel and fault evaluation, RF/wireless/OTA review, detection validation,
report, cleanup and retest. Use the plan, matrix checker, finding and HSM
templates, and `scripts/validate.py` at every gate. The independent reviewer
signs the package before release or supplier exchange.

## Deliverables

- `device-assessment-plan.md`: authorization, scope, inventory, safety and
  rework plan.
- `test-matrix.yaml`: validated case matrix with positive, negative and
  detection cases.
- `finding-records.md`: severity, evidence, remediation and retest status.
- `hsm-readiness-review.md`: HSM and secure element evidence and gaps.
- `security-assessment-report.md`: summary, method, results, detection and
  limitations.
- `run-manifest.json`: skill version, tool versions, case IDs, evidence hashes
  and approvals.

## Acceptance Criteria

- Authorization, rules of engagement, rework authorization and safety plan are
  explicit and complete.
- Matrix covers every required category with positive and negative cases,
  unique IDs, allowed safety levels and detection mappings.
- Non-invasive baseline precedes active, destructive or RF testing.
- HSM and secure element readiness is documented when in scope.
- Findings use the severity vocabulary, include remediation and retest, and
  redact secrets.
- No live field, third-party or unshielded RF action appears in the plan.
- All artifacts pass `scripts/validate.py` and reviewer approval is recorded.

## Validation Procedure

1. Run `python scripts/check_assessment_matrix.py <matrix.yaml>`; expect `OK`.
2. Run `python scripts/validate.py <artifact.md>` for each markdown artifact;
   expect `OK` and exit code 0.
3. Confirm every executed case has evidence hash and detection result.
4. Confirm reviewer gates in `checklists/review.yaml` are signed.
5. Confirm cleanup, zeroization of temporary copies and board restoration.
6. Record open items, deviations and limitations in the run manifest.

## Common Failure Modes

- Starting invasive tests before baseline capture or board documentation.
- Assuming readout protection works without testing the authorized unlock flow.
- Confusing safety fault injection with security fault attacks.
- Recording a debug pin as unlocked without confirming lifecycle state.
- Running RF without a shield or transmitting outside permitted frequencies.
- Treating a side-channel trace with no demonstrated impact as a finding.
- Leaving extracted firmware, keys or personal data outside the secure store.

## Guardrails

- Authorized bench devices only; never field, third-party or public targets.
- Destructive work requires explicit written approval and a spare.
- Do not bypass an approval gate to make CI or release green.
- Do not reproduce normative standards text; use identifiers and project
  interpretations.
- Redact secrets and personal data; hash evidence and store it securely.
- Keep human accountability for safety-critical and certification decisions.

## References

- `references/overview.md` for scope and engagement flow.
- `references/attack-surface-and-interfaces.md` for interfaces and checks.
- `references/firmware-and-memory-analysis.md` for extraction and analysis.
- `references/side-channel-and-fault-injection.md` for bounded evaluation.
- `references/rfid-nfc-and-wireless.md` for shielded RF testing.
- `references/hsm-and-secure-element.md` for HSM review and future hooks.
- `references/lab-safety-and-evidence.md` for safety and evidence handling.
- `references/detection-and-anti-tamper.md` for telemetry validation.
- `references/test-case-catalog.md` for original seed cases.

## Copyright-safe standards references

| Rule ID | Standard identifier | Clause map | Axiom interpretation |
|---|---|---|---|
| HWS-STD-01 | NIST SP 800-115 | Technical security testing guidance | Use planning, execution and reporting structure as method references; do not copy text. |
| HWS-STD-02 | NIST SP 800-193 | Platform firmware resiliency | Review protection, detection and recovery of firmware and trust anchors. |
| HWS-STD-03 | ISO/SAE 21434 | Clauses 5-15 | Tie hardware and HSM tests to lifecycle security work products where applicable. |
| HWS-STD-04 | UNECE R155 | Annex 5 and management-system clauses | Record evidence useful for vehicle cybersecurity management; do not claim approval. |
| HWS-STD-05 | IEC 62443 | Industrial control system security scope | Align device hardening and zone-conduit evidence to project interpretations. |
| HWS-STD-06 | FIPS 140-3 | Cryptographic module validation scope | Record claimed validation identifiers only when evidence is supplied; never self-certify. |
| HWS-STD-07 | ISO 26262 | Functional safety scope | Keep safety impact and stop conditions separate from security severity. |

## Impact tiers

| Tier | Description | Required review |
|---|---|---|
| Reversible bench test | Documentation, passive capture, authorized read-only query | Builder self-check plus reviewer spot-check |
| Bounded active test | Debug access attempts, firmware verification, shielded RF | Reviewer gate before execution |
| High-impact bench test | Glitch fixture, side-channel campaign, secure boot or HSM lifecycle tests | Reviewer and safety approver before execution |
| Destructive or release-critical | Chip-off, rework, fuse change, irreversible lifecycle transition, certification claim | Written owner, rework authorization and human accountable approval |

Rule impact assignments:

| Rule ID | Impact tier | Reason |
|---|---|---|
| HWS-STD-01 | High-impact bench test | Planning and evidence quality govern the whole campaign. |
| HWS-STD-02 | Bounded active test | Firmware resilience checks can change boot state. |
| HWS-STD-03 | High-impact bench test | Scope maps to safety and security acceptance. |
| HWS-STD-04 | Bounded active test | Evidence is revisited at each gate. |
| HWS-STD-05 | Reversible bench test | Hardening alignment review is read-mostly. |
| HWS-STD-06 | Reversible bench test | Validation claim review is evidence-only. |
| HWS-STD-07 | High-impact bench test | Safety stop conditions gate physical tests. |

## Deviation management

Record every deviation from the plan, matrix, safety limit or tool procedure
with Rule ID, reason, file or case location, approver and date (Straion
pattern). Examples: substituting a debug probe, changing a voltage envelope,
skipping a negative case, waiving a destructive step or using an unlisted
firmware revision. Deviations are reviewed with the finding package and never
silently folded into the plan. Any deviation affecting safety, authorization,
destructive scope or HSM lifecycle requires human approval before retest.

## Builder + reviewer pairing

The builder prepares the plan, matrix, evidence and report. A separate
reviewer independently verifies authorization, rework approval, safety level,
matrix coverage, evidence integrity, severity, HSM claims, detection mappings
and secret redaction. The builder cannot self-approve destructive actions,
security-critical findings or readiness conclusions. Reviewer sign-off is
recorded in the run manifest.

## Three-zone autonomy

- Core and evidence zone: evidence records, safety-critical findings,
  certification or qualification artifacts and release baselines are
  human-controlled; AI must not alter them without an explicit approved change
  request.
- Gray zone: assessment plans, HSM readiness judgments, test configuration
  affecting safety and verification results require human approval at each
  gate.
- Non-critical zone: reference notes, template wording, tool glue and
  documentation may be drafted autonomously subject to review.
