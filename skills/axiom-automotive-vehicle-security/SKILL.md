---
name: axiom-automotive-vehicle-security
title: Automotive and Vehicle Security Assessment
description: >
  Plans and executes authorized hands-on security verification for vehicles,
  ECUs, in-vehicle networks, IVI systems, RF entry, EV charging and HSM-backed
  secure boot. Produces a scoped test matrix, finding records and a detection-
  aware assessment report. Use when an automotive or vehicle security
  assessment, red-team bench validation or HSM secure boot readiness review
  must be performed in an authorized laboratory.
version: 1.2.0
author: PRATIK PATIL
license: Apache-2.0
domains: [automotive]
platforms: [mcu, mpu, embedded-linux, autosar-classic, autosar-adaptive]

axiom:
  dotted_name: axiom.automotive.vehicle.security.assessment
  domain: automotive
  subdomain: cybersecurity
  category: security
  maturity: experimental
  owner: axiom-embedded
  tags: [automotive, cybersecurity, vehicle-security, can, uds, hsm, secure-boot]
  related_skills:
  - automotive-cybersecurity
  - axiom-vehicle-cybersecurity
  - security
  - axiom-diagnostics-uds
  - axiom-can-network-design
  - axiom-v2x-communication
  - axiom-hardware-security
  checklists:
  - checklists/review.yaml
  - checklists/authorization-and-lab-checklist.md
  templates:
  - templates/assessment-plan.template.md
  - templates/finding-report.template.md
  - templates/hsm-readiness-review.template.md
  - templates/test-matrix.template.yaml
  scripts:
  - scripts/validate.py
  - scripts/check_test_matrix.py
  lifecycle: [discover, plan, implement, verify, evidence]
  standards:
  - ISO/SAE 21434
  - UNECE R155
  - UNECE R156
  - ISO 14229-1
  - ISO 11898
  - ISO 15765-2
  - ISO 15118
  - ISO 14230
  artifact_types:
  - assessment plan
  - test matrix
  - finding record
  - security assessment report
  - detection rule
  mcp_tools: [run_skill, validate_skill]
  risk_level: high
  review_required: true
  safety_critical: true
  activity: cybersecurity
  capability_kind: domain-specific
  primary_domain: automotive
  risk_class: high
  lifecycle_phases: [discover, plan, implement, verify, evidence]
  standard_ids: [iso-sae-21434, unece-r155, unece-r156]
  inputs:
  - authorized scope and rules of engagement
  - vehicle and ECU inventory
  - laboratory or bench access
  - safety plan
  - objective and constraints
  outputs:
  - assessment plan
  - test matrix
  - finding records
  - security assessment report
  - run manifest
  required_tools:
  - validate_skill
  optional_tools:
  - run_skill
---
# Automotive and Vehicle Security Assessment

This skill is original AxiomEmbedded content. It complements the TARA and
governance flows in `automotive-cybersecurity` and `axiom-vehicle-cybersecurity`
with an authorized, evidence-driven laboratory method for hands-on vehicle
security verification. It does not replace legal, functional-safety or
type-approval review.

## Purpose

Provide a repeatable way to plan, execute and report authorized automotive
security verification across in-vehicle buses, diagnostics, ECUs, firmware,
infotainment, RF entry systems, GNSS receivers, EV charging interfaces and
HSM-backed secure boot. The skill keeps every test tied to an authorization
record, a safety level, a positive or negative expectation, a detection rule
and a reviewer gate.

## Scope and Authorization

Record `Authorized by:` and `Rules of engagement:` in every plan and report.
The authorization must name the target vehicles, ECUs, bench rigs, radio
spectrum and dates, plus a stop contact and an escalation path. Tests may run
only on owned, borrowed or explicitly authorized equipment:

- Bench or isolated benches: `bench`, `isolated`, `hil`.
- Shielded RF enclosure for key fob, GNSS and wireless tests: `shielded`.
- Live vehicles, public roads, customer vehicles and production fleets are
  out of scope. If the request requires them, refuse and propose a bench plan.

Destructive actions (chip-off, memory rewrite, bricking, irreversible fuse
blowing) need a separate `destructive_authorized: true` record and a recovery
plan. Never test against third-party vehicles, public infrastructure or
unlicensed spectrum.

## When to Use

- An authorized vehicle security assessment, red-team exercise or ECU bench
  test must be organized into a traceable plan and report.
- A CAN/CAN FD, UDS, OBD-II, IVI, key fob, GNSS or ISO 15118 test campaign
  needs positive and negative cases with detection coverage.
- Secure boot, HSM/SHE, SecOC or secure diagnostics behavior must be reviewed
  before release or during supplier assurance.
- A blue team needs detection rules derived from observed attack behavior.

## When Not to Use

- Governance-only TARA work: use `automotive-cybersecurity` or
  `axiom-vehicle-cybersecurity` first, then return here for verification.
- Physical hardware extraction or side-channel/glitch work: pair with
  `axiom-hardware-security`.
- Safety fault campaigns such as FMEA/FI or SPFM/LFM analysis: use
  `fault-injection` and the functional-safety skills.
- Homologation, type approval or certification claims: produce evidence for a
  qualified assessor; do not claim compliance from a heuristic checker.

## Required Inputs

- `authorized_scope`: owner, signer, date, target list, rules of engagement.
- `vehicle_inventory`: ECU list, bus topology, protocol matrix, firmware
  versions, access points and bench rig identifiers.
- `objective`: release gate, supplier audit, design review or research goal.
- `safety_plan`: isolation method, power limits, stop conditions, recovery and
  incident contacts.

## Optional Inputs

- DBC, ARXML, ODX/PDX or diagnostic extracts; prior TARA and threat model.
- Known firmware hashes, HSM fixture capability and key ceremony records.
- Existing IDS rules, telemetry pipelines and fleet detection logs.
- Bench wiring diagrams, adapter inventory, RF shielded enclosure details.

## Prerequisites

- A valid authorization and lab booking, with a named safety approver.
- Isolated bench power supply and a recoverable target or known-good spare.
- Toolchain checked for version, licensing and calibration.
- Reviewer assigned under the builder + reviewer contract in this repository.
- For destructive steps: written owner approval and a spare unit.

## Attack Surface Model

| Layer | Representative target | Typical interfaces | Evidence focus |
|---|---|---|---|
| Physical access | OBD-II port, harness, debug pads | CAN adapter, UART, JTAG/SWD | Bench setup log, signal capture |
| In-vehicle network | CAN, CAN FD, LIN, Ethernet | SocketCAN, python-can, logic analyzer | Frame captures, timestamps, IDs |
| Diagnostics | UDS, KWP2000, OBD-II | ISO-TP, DoIP, Scapy Automotive | Request/response matrix, NRCs |
| ECU boot and firmware | Bootloader, flash, OTP | Boot mode pins, SPI/NAND, JTAG | Firmware hashes, readback diff |
| Infotainment and telematics | Android Automotive, QNX, Linux | ADB, network services, update path | Service inventory, auth checks |
| RF entry | RKE, PKES, immobilizer | SDR, shielded antenna, signal generator | Captures, replay/relay results |
| Positioning | GNSS/GPS receiver | Shielded RF enclosure, simulator | Fix validity, spoof detection |
| EV charging | ISO 15118, PLC, V2G TLS | Charger simulator, PLC tap | Handshake, certificate, state trace |
| HSM and secure boot | HSM, SHE, EVITA, TPM, TEE | Secure debug, key lifecycle, SecOC | Chain of trust, debug lock, counters |
| Cloud and update | OTA, telematics backend | Update client, signed manifests | Signature, rollback, recovery tests |

## Methodology

Use the following ten-phase method. Each phase emits an artifact and ends at a
review gate; later phases may not begin without the prior gate.

1. Authorize and scope: confirm signer, rules of engagement, safety level,
   prohibited actions and data handling. Record the authorization in the plan.
2. Inventory and model: map ECUs, buses, gateways, diagnostics, update paths,
   RF interfaces, charging interfaces and HSM/secure boot assets. Link threats
   from the TARA to concrete test candidates.
3. Build the passive baseline: capture normal bus traffic, diagnostic sessions,
   boot logs, software versions and RF/GNSS behavior before transmitting any
   stimulus. Preserve hashes and timestamps.
4. Exercise diagnostics: enumerate services, sessions, security access,
   read/write identifiers, routines, DTCs and negative responses on the bench.
5. Inspect ECU boot and firmware: review boot strap paths, secure boot state,
   debug port lifecycle, firmware extraction consent, signatures, anti-rollback
   counters and recovery behavior.
6. Review IVI and telematics: enumerate exposed services, update channels,
   credential storage, local privilege boundaries and network access controls.
7. Probe RF, GNSS and EV charging in the required shielding: test replay,
   relay, jamming resistance, spoof detection, TLS/certificate checks and V2G
   state handling under controlled conditions.
8. Review HSM and secure boot readiness: verify trust anchors, key
   provisioning, zeroization, lifecycle transitions, debug authentication,
   SecOC and secure diagnostics. Record gaps as findings.
9. Validate detection and response: reproduce each attack against the agreed
   detection stack, map the events to rules, measure false positives and
   document response gaps.
10. Report, clean up and retest: write findings with severity and evidence,
    restore the bench, remove credentials and captured secrets, then retest
    fixes with the same case IDs.

## Execution Workflow

1. Parse inputs and refuse work when authorization, scope or safety data is
   missing.
2. Copy `templates/assessment-plan.template.md` and fill the scope,
   authorization, inventory, roles and safety boundaries.
3. Copy `templates/test-matrix.template.yaml` and select the categories that
   match the mapped attack surface. Keep at least one positive and one negative
   case per selected category.
4. Run `python scripts/check_test_matrix.py <matrix.yaml>` before executing
   any test. Resolve every error before bench time.
5. Execute cases in ascending risk order, starting with passive observation.
   Capture evidence per case and never mix test traffic with normal logs.
6. Record each deviation from the planned case in the deviation register.
7. After bench work, draft `templates/finding-report.template.md` and, when
   HSM scope applies, `templates/hsm-readiness-review.template.md`.
8. Run `python scripts/validate.py <report.md>` for every deliverable.
9. Submit the package to the assigned reviewer and obtain a human approval
   before release, retest sign-off or supplier exchange.
10. Publish the run manifest with scope, tool versions, case IDs, evidence
    hashes and open limitations.

## Lab Setup and Toolchain

Keep commands version-pinned in the plan and record adapter firmware.

| Capability | Typical tools | Guardrail |
|---|---|---|
| Virtual CAN bench | `ip link add dev vcan0 type vcan`, `python-can` | Prefer virtual buses for first dry runs |
| CAN capture and replay | `candump`, `cansniffer`, `canplayer`, `cansend` | Replay only on authorized bus |
| DBC decoding | `cantools decode` and signal checks | Validate signal layout against spec |
| UDS and ISO-TP | `isotp`, Scapy Automotive, diagnostic tester | Capture each request and response |
| CAN FD | CAN FD adapter and analyzer | Verify bit timings and MTU |
| Hardware access | Logic analyzer, UART/SWD/JTAG fixture | Use `axiom-hardware-security` |
| RF entry | SDR, shielded enclosure, signal generator | Transmit only inside shield |
| GNSS | GNSS simulator and shielded antenna | Never radiate outside enclosure |
| EV charging | PLC tap, charger simulator, TLS tooling | Isolate from live grid/vehicle |
| HSM and secure boot | Vendor debug tooling, secure element fixture | Follow key ceremony and lock rules |

Each bench needs a wired emergency stop or current limit, known-good firmware
backups, labeled cables, ESD protection and a recovery plan for each target.
Do not store extracted keys or credentials in the repository. Keep secrets in
the agreed secure evidence store, redact them in reports and destroy temporary
copies during cleanup.

## Test Matrix and Case Design

Test categories cover the full vehicle surface:

- `can-bus`: passive capture, signaling, spoofing, replay, bus-off, gateway
  filtering and fuzzing limits.
- `diagnostics`: UDS/KWP2000/OBD-II enumeration, session and security access
  behavior, negative responses, DTC/DID/routine boundaries.
- `firmware`: boot mode, signed update, anti-rollback, debug lifecycle,
  firmware extraction consent and recovery.
- `ivi`: Android Automotive, QNX and Automotive Linux services, update paths,
  local privilege boundaries and data exposure.
- `rf-key-fob`: rolling code, replay, relay resistance, jamming detection and
  immobilizer interactions inside a shield.
- `gnss`: spoofing/jamming resistance, plausibility checks and safe-state
  behavior inside a shield.
- `ev-charging`: ISO 15118, PLC, TLS, Plug and Charge, V2G state handling and
  certificate validation against a simulator.
- `hsm-secure-boot`: trust anchor, secure boot, secure diagnostics, SecOC,
  key lifecycle, debug lock and zeroization evidence.
- `detection`: IDS/IPS and telemetry validation for the behaviors exercised in
  the other categories.

Every case in the YAML matrix needs `id`, `category`, `case_type` (`positive`
or `negative`), `protocol`, `objective`, `expected_secure_result`,
`safety_level` (`bench`, `isolated`, `shielded` or `hil`), `evidence` and
`detection_mapping`. Mark `destructive: true` only when the engagement grants
`destructive_authorized: true`. The checker requires every required category to
appear with both a positive and a negative case, unique IDs, no live or
public-road safety level and a non-empty detection mapping.

## HSM and Secure Boot Readiness

Treat the HSM and secure boot chain as a first-class scope item whenever the
vehicle or ECU contains a secure element, HSM, SHE, EVITA, TPM, TEE or
ROM-based trust anchor. Review:

- Trust anchor provenance and immutable boot stages.
- Secure boot signature verification, revocation and failure fallback.
- Debug authentication and lifecycle states (open, restricted, locked,
  provisioned, RMA), including unlock authorization.
- Key provisioning, storage isolation, export restrictions, backup, rotation,
  revocation and zeroization on tamper or decommission.
- Secure diagnostics (for example UDS 0x27/0x29 authentication and
  authorization), SecOC freshness counters and key distribution.
- Secure OTA: signed manifest verification, anti-rollback counters, recovery
  slot integrity and fail-safe behavior.
- Randomness quality, attestation, tamper detection, side-channel and fault
  resistance claims, and available test evidence.
- HSM firmware/driver version, CVEs and update process.

Use `references/hsm-vehicle-security.md` and
`templates/hsm-readiness-review.template.md`. This skill records readiness
evidence and gaps; future HSM-specific skills can extend the scope with
certification-profile work, key ceremonies or detailed side-channel programs.
Never claim HSM certification or compliance from checklist results alone.

## Detection and Defense Engineering

For every executed case, define how the defended system should observe it:

- CAN IDS: frequency, inter-arrival timing, payload plausibility, arbitration
  patterns, bus-off and gateway filter behavior.
- Diagnostics: unexpected sessions, authentication failures, brute-force or
  lockout patterns, read/write attempts outside service schedules.
- Firmware and boot: signature failures, rollback attempts, debug unlock
  attempts and recovery mode entry.
- RF/GNSS: replay timing, signal power anomalies, impossible motion,
  jamming/signal loss and spoof likelihood.
- EV charging: TLS/certificate errors, unexpected state transitions, PLC
  anomalies and V2G message sequencing.
- Telemetry/SIEM: correlation rules joining bus, diagnostic, RF and backend
  events with asset identity and time source.

Write detection tests against known-good baselines and record false positives.
A finding is not complete until the defense and detection impact is recorded.

## Findings and Severity

Findings use `critical`, `high`, `medium`, `low` or `informational` with a
clear rationale, affected asset, reproduction steps, evidence references,
detection mapping and remediation guidance. Severity considers safety impact,
attack surface exposure, required access, exploitability and recoverability.
Do not inflate severity because a test tool reports a packet; validate impact
on the authorized bench. Separate confirmed findings from observations and
open questions. Record negative results too, because they are evidence of
control effectiveness.

## Safety, Legal, and Responsible Handling

- Stop immediately on smoke, overheating, unexpected actuator movement,
  uncontrolled bus error, RF interference outside the enclosure or any
  safety-critical symptom.
- Keep wheels raised or drive loads clamped; isolate high-voltage batteries and
  treat EV work as high-voltage work under the site safety plan.
- Use a shielded enclosure for any intentional RF transmission and do not
  interfere with licensed spectrum, public roads or nearby devices.
- Never exfiltrate real customer data, keys or production credentials; use
  bench fixtures, sanitized dumps and redaction.
- Do not publish exploit detail that enables misuse without the agreed
  disclosure process and owner approval.
- Escalate safety, legal or privacy concerns to the named approver and pause
  the engagement until resolved.

## Tool Invocations

- `run_skill{skill_id: axiom-automotive-vehicle-security, dry_run: true}`
  before starting an engagement.
- `validate_skill{skill_id: axiom-automotive-vehicle-security}` as a gate.
- `python scripts/check_test_matrix.py templates/test-matrix.template.yaml`
  to verify matrix structure.
- `python scripts/validate.py <artifact.md>` for every report or plan.
- Use `axiom-hardware-security` when physical extraction, glitching or side
  channel work is added to the scope.

## Decision Rules

- Missing authorization, scope, signer or safety plan: stop and request them.
- Request for live vehicle, public road, third-party target or unshielded RF:
  refuse and offer a bench or shielded alternative.
- Any test category without positive and negative cases: matrix is incomplete.
- Destructive case without explicit destructive authorization: block.
- HSM finding affecting secure boot, key protection or debug lock: severity is
  at least high until the owner documents compensating controls.
- Detection mapping missing or untested: open observation, not closed finding.

## Workflow

The operational workflow is: authorize, model, baseline, test, validate
detection, report, review and retest. Use the plan template at the start, the
matrix checker before every execution window, the finding and HSM templates
after evidence collection, and `scripts/validate.py` before human review.
Never skip the reviewer gate for safety-critical or high-risk outputs.

## Deliverables

- `assessment-plan.md`: authorization, scope, inventory, safety plan, roles.
- `test-matrix.yaml`: full case set with positive, negative and detection
  mapping, validated by the checker.
- `finding-records.md`: finding ID, severity, evidence, remediation, retest
  status.
- `hsm-readiness-review.md`: HSM and secure boot evidence and gaps when in
  scope.
- `security-assessment-report.md`: executive summary, method, results,
  detection coverage, limitations and sign-off.
- `run-manifest.json`: skill version, tool versions, case IDs, evidence hashes
  and approval state.

## Acceptance Criteria

- Authorization, rules of engagement and safety boundaries are explicit.
- The matrix covers all selected categories with unique IDs, positive and
  negative cases, allowed safety levels and detection mappings.
- Every executed case has evidence, result and detection outcome.
- HSM and secure boot readiness is documented when HSM scope applies.
- Findings use the severity vocabulary and include remediation and retest.
- No live vehicle, public road, unshielded RF or unauthorized destructive test
  appears in the plan.
- All deliverables pass `scripts/validate.py` and reviewer approval is
  recorded.

## Validation Procedure

1. Run `python scripts/check_test_matrix.py <matrix.yaml>`; expect `OK`.
2. Run `python scripts/validate.py <artifact.md>` for each markdown artifact;
   expect `OK` and exit code 0.
3. Confirm each executed case has evidence and detection mapping.
4. Confirm the reviewer gate, cleanup, redaction and recovery checks.
5. Record limitations and open items in the run manifest.

## Common Failure Modes

- Reporting a passive scan as a confirmed vulnerability without impact proof.
- Running replay or fuzzing without a baseline or bus termination plan.
- Forgetting negative tests and missing fail-open behavior.
- Testing RF without a shield or testing on a live vehicle.
- Accepting HSM claims without lifecycle, key ownership or debug lock evidence.
- Omitting detection mappings and leaving secrets in temporary files.

## Guardrails

- Authorized bench targets only; no live vehicle or public road action.
- Do not bypass an approval gate to make a release pass.
- Do not reproduce proprietary standards text; use identifiers and clause maps.
- Redact secrets and personal data; hash evidence in the agreed secure store.
- Keep the human accountable for safety-critical findings and decisions.

## References

See `references/` for overview, attack surface, lab toolchain, detection, HSM, cases and reporting.

## Copyright-safe standards references

| Rule ID | Standard identifier | Clause map | Axiom interpretation |
|---|---|---|---|
| AVS-STD-01 | ISO/SAE 21434 | Clauses 5-15 | Apply lifecycle security activities to the engagement scope; map tests to TARA items without copying normative text. |
| AVS-STD-02 | UNECE R155 | Annex 5 and management-system clauses | Evidence that authorized security testing supports the manufacturer's CSMS; do not claim approval. |
| AVS-STD-03 | UNECE R156 | Software update clauses | Review signed updates, rollback and recovery as testable design properties. |
| AVS-STD-04 | ISO 14229-1 | Diagnostic service definitions | Use service identifiers and clause maps only; do not reproduce normative definitions. |
| AVS-STD-05 | ISO 11898 and ISO 15765-2 | CAN and transport protocol scope | Reference protocol roles and test interfaces; keep the report project-authored. |
| AVS-STD-06 | ISO 15118 | V2G communication scope | Test certificate, session and state handling with project-authored cases. |
| AVS-STD-07 | ISO 14230 | KWP2000 legacy diagnostics | Record legacy service coverage and risks without copying clause text. |

## Impact tiers

| Tier | Description | Required review |
|---|---|---|
| Reversible bench test | Passive capture, non-destructive read, virtual CAN | Builder self-check plus reviewer spot-check |
| Bounded active test | Diagnostic requests, controlled RF in shield, isolated EV charging | Reviewer gate before execution |
| High-impact bench test | Replay, fuzzing, secure boot or HSM debug interactions | Reviewer plus safety approver before execution |
| Destructive or release-critical | Chip-off, fuse change, irreversible update, supplier release claim | Written owner and human accountable approval |

Rule impact assignments:

| Rule ID | Impact tier | Reason |
|---|---|---|
| AVS-STD-01 | High-impact bench test | Scope and TARA mapping affect acceptance. |
| AVS-STD-02 | Reversible bench test | Readiness evidence is revisited on every gate. |
| AVS-STD-03 | Bounded active test | Update tests alter target state when executed. |
| AVS-STD-04 | Bounded active test | Diagnostic sessions have side effects. |
| AVS-STD-05 | Bounded active test | Bus activity can disturb the bench. |
| AVS-STD-06 | Bounded active test | Charging state transitions need isolation. |
| AVS-STD-07 | Reversible bench test | Legacy diagnostics coverage review is read-mostly. |

## Deviation management

Record any deviation from the matrix, safety level or tool procedure with
Rule ID, reason, file or case location, approver and date (Straion pattern).
Examples: skipped case, bus adapter change, different firmware or waived
negative test. Safety or security scope deviations require human approval.

## Builder + reviewer pairing

The builder prepares the plan, matrix, evidence and report. A separate
reviewer checks authorization, scope, safety level, coverage, severity, HSM
evidence, detection mappings and redaction. No self-approval.

## Three-zone autonomy

- Core and evidence zone: evidence records, safety-critical findings, certified artifacts and release baselines are human-controlled; AI must not alter them without an explicit approved change request.
- Gray zone: test plans, HSM readiness judgments and safety-impacting changes require human approval at each gate.
- Non-critical zone: reference notes, templates, tool glue and documentation may be drafted autonomously subject to review.
