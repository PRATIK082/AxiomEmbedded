---
name: automotive-ota
description: >
  SOTA/FOTA campaigns per UNECE R156/SUMS, A/B + delta updates, UCM, rollback,
  backend-to-vehicle chain. Use for updateable fleets or type-approval evidence.
  Use when automotive ota tasks arise in automotive projects.
version: 1.2.1
domains: [automotive]
platforms: [mcu, mpu, autosar-classic, autosar-adaptive]

axiom:
  dotted_name: axiom.legacy.automotive-ota
  domain: automotive
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: [axiom-automotive-release-readiness, axiom-zonal-architecture]
  checklists: [checklists/automotive-ota-checklist.md]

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
# automotive-ota -- Software update and campaign capability

## Purpose

Reusable AxiomEmbedded capability for backend-to-vehicle software updates: Software Update
Management System (SUMS) per UNECE R156, SOTA/FOTA campaign management, A/B plus delta
packaging, Update-and-Config-Management (UCM) behaviour, rollback discipline, and the
bootloader-anchored vehicle trust chain.

## Objectives

- Stand up an R156-recognisable SUMS: version control, update integrity, dependency/
  compatibility checks, rollback, audit trail.
- Deliver A/B (slot) plus delta update packages with atomic activation.
- Define UCM behaviour (transfer, verify, install, activate, rollback, status reporting).
- Run campaigns: eligibility, rollout waves, consent, safe-state gating, retry/resume,
  backend-to-vehicle evidence chain.
- Anchor every update in the bootloader trust chain (`skills/bootloader/`,
  `skills/automotive-diagnostics/` FBL path).

## Prerequisites

- Bootloader with verify-before-jump, trial/permanent slots, anti-rollback
  (`skills/bootloader/`); diagnostics/FBL path where UDS programming is used.
- Connectivity bearer via `skills/automotive-networks/`; key/certificate custody defined.
- Baselines recorded (verify before citing): UNECE R156 (SUMS), ISO 24089 (software-update
  engineering), AUTOSAR Adaptive UCM, ISO/SAE 21434 (update threat linkage).
- Domain overlay loaded: `domains/automotive/` (mandatory).

## Outcomes

- `requirements/ota-requirements.md`: SUMS obligations, package types, compatibility matrix,
  rollback/safe-state/consent requirements.
- `architecture/ota-architecture.md`: backend -> connectivity -> UCM -> bootloader data flow,
  key/verification points, campaign states.
- `packages/` signed delta/full images with manifest + UCM adapter.
- `test/` package-verification, install/rollback, campaign-simulation, power-loss, backend-chain tests.
- `evidence/` SUMS-traceable update records per campaign.

## Time estimate

- SUMS + package/UCM design: 3-5 days. Campaign pipeline + backend stub: 5-8 days.
  Rollback/power-loss/campaign hardening: 3-5 days.

## Resources (public landing pages only)

- UNECE WP.29: `https://unece.org/transport/vehicle-regulations`
- ISO 24089: `https://www.iso.org/search.html?q=24089`
- ISO 14229 (FBL context): `https://www.iso.org/search.html?q=14229`
- ISO 13400 (DoIP bearer): `https://www.iso.org/search.html?q=13400`
- ASAM overview: `https://www.asam.net/standards/`
- AUTOSAR Adaptive (UCM): `https://www.autosar.org/standards/adaptive-platform`
- OPEN Alliance: `https://www.opensig.org/`

## Execution Workflow

1. Run the triage gate and record the baseline.
2. Record the version pair and the dependency owners.
3. Classify the deployment archetype and derive the capability set.
4. Walk the OTA state machine (Rule 1) with the package rules (Rule 2).
5. Define the UCM behaviour contract (Rule 3) and the campaign chain (Rule 4).
6. Write the campaign telemetry contract before measuring anything.
7. Execute the integration and test strategy; record evidence per step.
8. Validate: verification checklist, traceability, and human review of
   safety/security deltas.

## Triage Gate (before any campaign code)

Four questions, in order, each recorded:

| Step | Question | Recorded output |
|---|---|---|
| 1 Project state | New vehicle program or an existing fleet campaign? | Baseline: none, or the current software manifest, UCM configuration, and package version list |
| 2 Hardware | Which ECU class, gateway, and connectivity bearer? | Target set: ECUs, processors, transfer path (telematics unit, diagnostic interface, DoIP), power state |
| 3 Platform | Which update stack? | AUTOSAR Adaptive UCM, diagnostics-based classic reprogramming, Linux or RTOS update agent, or backend only |
| 4 Manifest | Which versions are declared today? | Package versions, base platform version, bootloader version, and the type-approval-relevant version list |

Rules:

- Read the vehicle software manifest and the UCM version list before
  advising. A remembered package layout is a guess, not a fact.
- Never assume the update mechanism from the ECU name: the same ECU can be
  updated by a classic tester, an Adaptive UCM, or a bootloader-specific path.
- If the safe-state, consent, or power conditions are unknown, stop before
  designing the campaign.
- Record the applicable regulation identifiers (UNECE R156 for the SUMS,
  UNECE R155 for the security linkage, and the Cyber Resilience Act where the
  product is in scope) and let the compliance overlay own interpretation.
  Never reproduce normative text.

## Version Discipline for Vehicle Software

### The two-axis pair

The pair is (software package version, base platform version): the
application package and the OS, RTOS, middleware, or basic-software release
it runs on. Read both from the vehicle software manifest.

| Package version | Base platform version | Status | Evidence |
|---|---|---|---|
| X.Y.Z | X.Y.Z | Supported / untested / incompatible | Package test, vehicle test, trial-boot log |

Rules:

1. Upgrade package and base platform in tandem. Moving one axis alone
   produces a pair nobody tested; a supplier note that allows a split must be
   cited.
2. Every ECU in the target set reports its pair. A mixed fleet is explicit,
   never accidental.
3. "Supported" means package verification, install, trial boot, and
   confirmation on the target hardware.
4. Keep the pair in the SUMS compatibility matrix, not only in campaign
   tickets.

### Dependency ownership

| Dependency | Owner | Pinned version | Import source | May the campaign bump it? |
|---|---|---|---|---|
| Example: OEM application | OEM | Release ID | Vehicle manifest | Only with a SUMS change record |
| Example: supplier software | Tier-1 supplier | Release ID | Supplier package | Only through the supplier release |
| Example: base platform | Platform owner | Release ID | Platform manifest | Only through a platform release |

A dependency changes only through its owner. Imported supplier manifests
move as a whole with the supplier release.

### Pinning rules

- Production packages use tagged release IDs only. A branch, a commit hash,
  or "latest" in a campaign manifest is a finding.
- The software manifest is under configuration control and reproducible.
- A version that cannot be read from the vehicle is an open item, never an
  assumed value.

### Version-aware API notes

Before writing UCM or tester code, check the release notes for the pair: UCM
service names, status fields, manifest schema, diagnostic routine identifiers,
and configuration parameter names. Change classes: rename, signature or schema
change, blocking to async, new mandatory field, removed fallback. Bootloader
changes count too: image format, slot metadata, and the anti-rollback counter.

### Breaking-change log

| Package version | Date | Changed | Migration action | Test re-run |
|---|---|---|---|---|
| X.Y.Z | YYYY-MM-DD | Short name of the change | What must change in UCM, package, or tester | Which vehicle test proves it |

## Update Service Composition by Archetype

| Archetype | Capability set | Typical trigger |
|---|---|---|
| Bench ECU | UCM or tester, package verification, trial boot, rollback, local logging | First integration of a package on one ECU |
| Connected vehicle | Campaign client, UCM, update manifest, status reporting, consent and safe-state gates, remote logging | A vehicle that receives campaigns over the air |
| Fleet backend | Campaign manager, eligibility, wave control, version inventory, audit records, package distribution, key-management interface | Many vehicles with rollout and evidence obligations |

Compose from the archetype; subtract only with a recorded reason. "No
rollback" or "no consent gate" needs an explicit exception with an owner and
an expiry.

## Rule 1 -- OTA state machine (normative for this skill)

```text
Idle -> Eligible -> Downloaded -> Verified -> Staged
  -> InstallGated(safe-state+consent) -> Installing
  -> TrialBoot -> Confirmed | RolledBack
Confirmed -> Idle (report). Any failure -> Failed(safe prior image) -> Idle.
```

1. Advance only on recorded guard: eligibility (VIN/variant/version/dependency match),
   integrity (hash + signature), safe-state (parked/speed/power interlock), consent where required.
2. `TrialBoot` is mandatory: new image runs self-test before `Confirmed`; unconfirmed images
   never survive the next reset.
3. `RolledBack` restores the prior confirmed image and emits an auditable event with reason
   code; silent fallback is forbidden.
4. Backend status mirrors vehicle truth; divergent reports block campaign closure.

## Rule 2 -- Package rules (A/B + delta)

1. **A/B discipline:** inactive slot written, verified, then atomically activated; single-slot
   targets use bootloader swap/scratch with the same trial/confirm semantics.
2. **Delta discipline:** base-version pinned in manifest; delta applies only to exact base hash;
   reconstruction hash must equal full-image hash before activation. Fallback to full image on mismatch.
3. **Manifest minimum:** target ECU(s), from/to versions, dependencies, size, hashes, signatures,
   anti-rollback counter. Unsigned or counter-regressed packages rejected closed with an event.
4. **Transport integrity:** resume-capable transfer with per-chunk checks; end-to-end signature
   verified on-vehicle, not only in backend.

## Rule 3 -- UCM behaviour contract

1. Transfer -> verify -> install -> activate -> rollback/status, each step individually reportable;
   a step is never skipped by configuration.
2. Concurrent-update policy explicit: parallel vs sequence, gateway/battery/network-load constraints.
3. Version reporting (R156-recognisable): every ECU reports type-approval-relevant versions on
   request; backend records match vehicle reports.
4. Configuration (where UCM-managed): parameter sets versioned with their software; partial config
   without its software is rejected.

## Rule 4 -- Campaign and backend-to-vehicle chain

1. Waves: canary -> expanded -> full, with halt/rollback criteria defined before wave one.
   No campaign without a stop rule.
2. Eligibility computed server-side and re-checked vehicle-side; both decisions logged.
   Mismatch -> hold, investigate, do not force.
3. Backend->vehicle chain: build-sign -> publish -> distribute -> vehicle verify -> install ->
   confirm -> report, each handover signed/logged so the chain is replayable in an audit.
4. Consent and safe-state gating are requirements with tests, including "consent withdrawn
   mid-download" and "safe-state lost mid-install" cases.

## OTA Path Architecture (client-first)

### Lifecycle order

1. Create the update client (UCM or update agent).
2. Register callbacks: update manifest, status, configuration, and command
   handling.
3. Wait for the backend session or the update trigger.
4. Start campaign work and report the current version set.

Registration before connect is intended, not a race. Callbacks run on the
update client thread, so shared state needs atomics for scalars or a mutex for
structs. A reset requested by the backend is answered first and executed after
the response is sent.

### Update chain (maps to Rule 1)

1. Release check: compare the installed version set against the campaign's
   package manifest.
2. Version compare: strict semantic ordering. Equal is not newer; a prerelease
   sorts below its release; never compare version strings lexicographically.
3. Download: resumable transfer, per-chunk checks, full-package hash.
4. Flash: the bootloader or UCM install step owns the write into the inactive
   slot.
5. Next-boot validation: self-test, watchdog, application heartbeat, and
   backend reachability prove the image before confirmation.
6. Rollback: failed validation restores the prior confirmed image and reports
   a reason code; silent fallback is forbidden (Rule 1.3).

### Preconditions

- Slot and partition check against the ECU memory map: inactive slot, scratch,
  configuration partition, bootloader reserve, and headroom for package
  growth. Do this before campaign design.
- TLS heap guard: measure the handshake peak with the real certificate chain,
  reserve headroom, and fail closed with a diagnosable error instead of
  running out of memory mid-download.
- No hardcoded token: credentials come from provisioning or a secret store.
  A token in source, history, or a committed configuration is a HIGH finding:
  rotate and remove.

### Integrity is not authorship

SHA-256 proves the bytes are intact and match what the sender intended;
anyone can compute a hash. Authorship is proven by the signature the
bootloader verifies against a provisioned public key (Rule 2.3). Report
integrity and authorship separately, and never present "hash verified" as
"authentic".

## Campaign Telemetry Contract (before measuring)

Record before the first campaign metric:

- Endpoints and direction: vehicle to backend status, backend to vehicle
  campaign manifest.
- Topology: ECU to gateway to telematics unit to backend, or direct on a
  bench.
- Payload schema and maximum size: version inventory, update state, progress,
  result, reason code, attempt counter.
- Cadence: on state change plus a heartbeat; parked-only reporting where the
  power state dictates.
- Channel and power-save mode: cellular, Wi-Fi, or wired; ignition state,
  voltage guard, and the battery budget for the install window.
- Security posture: mutual authentication, certificate rotation, signed
  manifest.

Measurement honesty:

| Claim | Provable only if | Otherwise report |
|---|---|---|
| Vehicle reported | Backend acknowledgement or a sequence audit | "Sent, not confirmed" |
| Fleet success rate | Known eligible count and known confirmed count at one point in time | "Unprovable" plus the missing evidence |
| One-way latency | Synchronized clocks or a single-observer timestamp | "Round-trip only" |
| Update duration | Install start and confirm timestamps from the vehicle record | "Estimate" |

- A send callback is not a receipt: it says "handed to the stack", not
  "arrived".
- Backend truth and vehicle truth are recorded separately; divergence blocks
  campaign closure (Rule 4.4).

## Bench Control Authority

- Commands carry an identity, an issue time, and an expiry.
- Expired, stale, or replayed commands never renew authority.
- STOP and a fresh re-arm are separate from reconnecting a dashboard. After
  STOP, authority requires an explicit re-arm.
- A network command never directly drives a bench relay or an actuator. The
  local application owns authority and fails safe when the link is lost.
- Log every bench command with timestamp and source; the log is evidence.

## Platform Fit

Be honest about what an update target can do. A stated limit is worth more
than a forced campaign.

| Target class | Fit | Path |
|---|---|---|
| Adaptive ECU with a UCM implementation | native | UCM-based campaign |
| Classic ECU with diagnostics-based reprogramming | supported | Tester or gateway over the UDS programming path |
| Linux or QNX head unit / gateway | supported | Update agent with A/B slots or delta packages |
| ECU without a reprogramming-capable bootloader | none | Service visit or ECU replacement; migrate to a supported design |
| Legacy vehicle without a telematics unit | none over the air | Manual or dealer update only |

Escape-hatch hierarchy:

| Tier | Path | Cost | Production caveat |
|---|---|---|---|
| 1 | UCM on an Adaptive ECU | Low | UCM configuration and backend contract must match |
| 2 | Diagnostics-based reprogramming through a tester | Medium | Physical access or an exposed gateway; session and power stability required |
| 3 | Dealer or service visit | High recurring | Not fleet-scale; slow security response |
| 4 | Migrate the ECU or platform to an update-capable design | Project cost | Legitimate and often correct when the design cannot be patched |

Negative capability statement: "This skill does not grant type approval or
homologation - it produces engineering evidence that the approval process can
use."

## Integration and test strategy

- Package tests: tampered payload, wrong base-version delta, regressed counter,
  truncated transfer/resume -- all rejected with reason codes.
- Vehicle tests: full download->trial->confirm and every abort edge, each ending on a
  bootable confirmed image.
- Power-loss matrix (with `skills/bootloader/`): cut at download, verify, stage, install,
  trial, confirm, rollback -- each boots to a working image with correct status report.
- Campaign simulation: eligibility mismatch, wave halt, backend/vehicle divergence,
  fleet-scale reconciliation.
- Security tests: key-rotation acceptance, revoked-key rejection, replay of older campaign
  package (must fail closed).

## Traceability

- SUMS obligation -> requirement -> package manifest -> UCM step -> vehicle test -> campaign
  record -> evidence id. Standards cited as number + version + identifier only.

## Compliance mapping (via overlays, not duplication)

- UNECE R156 (SUMS) as approval-facing frame; UNECE R155 / ISO/SAE 21434 for update-threat
  linkage; ISO 26262:2018 where updates touch safety functions. Never claim type approval
  or homologation from this heuristic skill.

## Acceptance Criteria

- The verification checklist below passes in full.
- Traceability is complete from SUMS obligation to evidence id.
- Assumptions, open questions, and deviations are recorded as artifacts.
- No type-approval or homologation claim is made from this skill's output.

## Verification checklist (gate: all must pass)

1. `scripts/verify_skill.py --skill automotive-ota` -> PASS.
2. State-machine coverage: every transition and abort edge tested.
3. Delta + full packages proven; wrong-base and regressed-counter rejected with events.
4. Trial/confirm/rollback demonstrated on hardware with power-loss cuts.
5. Campaign stop rules defined; halt and divergence cases tested.
6. Backend->vehicle chain replayable from signed records.
7. Traceability complete; no copied normative text.
8. Safety/security deltas flagged for human review before PR.
9. Triage gate recorded: project state, target set, update stack, manifest
   versions.
10. Version pair (package x base platform) recorded for every ECU in the
    target set; no floating pin in the campaign manifest.
11. Campaign telemetry contract recorded before the first metric; every
    reported number carries its evidence class.
12. Integrity and authorship reported separately; no "hash verified"
    presented as "authentic".

Load task-specific domain/platform/rule overlays before execution.






## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code. AI must not modify without human approval.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.



## Copyright-safe standards references

Identifiers and clause numbers only -- no normative text reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| aota-state-machine | UNECE R156 (SUMS scope) | HIGH |
| aota-package-integrity | ISO 24089 (software update engineering) | HIGH |
| aota-ucm-contract | AUTOSAR Adaptive UCM | HIGH |
| aota-campaign-audit | UNECE R156; UNECE R155 for security linkage | HIGH |
| aota-bootloader-trust | ISO/SAE 21434 (update threat linkage) | HIGH |
| aota-version-report | UNECE R156 (version reporting) | MEDIUM |
| aota-power-loss-recovery | ISO 26262-6 where the update touches a safety function (applicability recorded, never assumed) | HIGH |


## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety/security-critical; requires human approval and impact assessment |
| HIGH | Significant impact; requires review |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

### Rule impact assignments

| Rule ID | Impact tier |
|---|---|
| aota-state-machine | HIGH |
| aota-package-integrity | HIGH |
| aota-ucm-contract | HIGH |
| aota-campaign-audit | HIGH |
| aota-bootloader-trust | HIGH |
| aota-version-report | MEDIUM |
| aota-power-loss-recovery | HIGH |

Any rule not listed defaults to MEDIUM. No rule in this skill is CRITICAL by
default; a CRITICAL rating requires a recorded safety or security impact
assessment.

## Deviation management

Any deviation must be recorded with: Rule ID, reason, file/location,
approver, and date. CRITICAL-rule deviations require safety-lead approval
and an impact assessment. Deviations are first-class artifacts, not comments.

