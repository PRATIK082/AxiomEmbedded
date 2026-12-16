---
name: axiom-firmware-lifecycle
title: Firmware Lifecycle and Target Management
description: >
  Standardizes building, signing, flashing (via OpenOCD, J-Link, DFU, or
  U-Boot/TFTP), and resetting targets across silicon vendors, with binary hash
  recording and reproducible build discipline. Produces the trusted firmware
  identity (hash plus build provenance) that pre-check phases gate on before
  any test executes. Use when any campaign must flash, reset, or attest the
  firmware on a physical or virtual target.
version: 1.2.1
author: AxiomEmbedded
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu]
axiom:
  dotted_name: axiom.platform.validation.firmware_lifecycle
  domain: all
  maturity: experimental
  safety_critical: false
  activity: implementation
  capability_kind: platform
  primary_domain: all
  risk_class: medium
  inputs: [source tree, toolchain profile, target definition, signing policy]
  outputs: [firmware binary, binary hash, flash report, run manifest]
  required_tools: [run_skill]
  optional_tools: [validate_skill]
  lifecycle: [plan, implement, verify, evidence]
  standards: []
  artifact_types: [firmware binary, flash report, evidence package]
  mcp_tools: [run_skill, validate_skill]
  risk_level: medium
  review_required: true
  related_skills: []
---
# Firmware Lifecycle and Target Management

## Purpose

Own the path from source to running target: reproducible builds, image
signing, flashing across vendor toolchains (OpenOCD, J-Link, DFU, U-Boot/TFTP),
and deterministic reset. Every flashed image is attested by hash plus build
provenance; the pre-check phase of any campaign gates on this identity before
executing a single test.

## When to Use

- A campaign must build, flash, reset, or attest firmware on any target.
- A new silicon vendor or board needs a standard flash/reset path.
- Inputs below are available.

## When Not to Use

- As a substitute for qualified safety/security certification review.
- When the toolchain or target definition is absent (record the gap).

## Required Inputs

- Source tree and toolchain profile (compiler, flags, lockfile).
- Target definition (silicon, board, probe, interface, logical names).
- Signing policy (required keys, allowed bypasses, approver).

## Optional Inputs

- Prior flash reports, known-good hashes, factory image backups.

## Prerequisites

- `axiom doctor --skip-tests` green.
- Probe drivers installed; target reachable via the declared interface.

## Execution Workflow

1. Normalize the request into build target, image kind, and flash path.
2. Clean reproducible build; record compiler, flags, commit, and binary hash.
3. Sign per policy (or record an approved bypass with owner and expiry).
4. Pre-flash pre-check: probe reachable, target voltage present, image hash logged.
5. Flash via the vendor path (OpenOCD, J-Link, DFU, U-Boot/TFTP); verify by read-back.
6. Deterministic reset to a known state; capture boot log.
7. Validate structurally (scripts/ plus checklists/).
8. Summarize assumptions, risks, next actions.

## Decision Rules

- Reproducible builds only: same source plus same toolchain equals same hash.
- Read-back verification after every flash; a flash without verify is a failure.
- Signing bypasses require an owner and an expiry; silent bypasses are rejected.
- Prefer explicit configuration over invented defaults; flag every assumption.

## Tool Invocations

- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.

## Workflow

Follow Execution Workflow; record per-step evidence in the run manifest.

## Triage Gate (before any build or flash)

Four questions, in order, each recorded. Run this before step 2 of the
Execution Workflow.

| Step | Question | Recorded output |
|---|---|---|
| 1 Project state | Greenfield target or brownfield product? | Baseline: none, or the existing manifest, bootloader config, and flash layout |
| 2 Hardware | Which SoC family, board, probe, and interface? | Target definition: silicon, board, probe, transport, voltage |
| 3 Platform | Which RTOS and which SDK/toolchain family? | Platform pair and the update mechanism family it implies |
| 4 Manifest | Which versions are pinned today? | SDK version, RTOS version, bootloader version, toolchain version |

Rules:

- Read the manifest before proposing a build or flash command. A command
  remembered from another project is a guess, not an instruction.
- Never assume the update mechanism from the silicon alone: the same chip can
  use a bootloader-managed update or an RTOS-native update depending on the
  platform.
- If a step cannot be answered, record the gap and stop before flashing.
  Bring-up is its own task with its own evidence.

## Version Discipline (SDK x RTOS x toolchain)

### The two-axis pair, plus the toolchain

The pair is (SDK version, RTOS version), both read from the manifest. The
toolchain is a third, separately pinned axis because compiler drift changes
the binary hash even when the source is unchanged.

| SDK version | RTOS version | Toolchain | Status | Evidence |
|---|---|---|---|---|
| Pinned tag | Pinned tag | Named version | Supported / untested / incompatible | Build, boot, and one update round-trip on this exact pair |

Rules:

1. Upgrade SDK and RTOS in tandem. Moving one axis alone produces a pair
   nobody tested; a vendor note that allows a split must be cited.
2. Rebuild and re-attest after any axis moves: new binary hash, new flash
   report, new boot log.
3. "Supported" means build, boot, and one update round-trip on this exact
   pair. Anything less is "untested".
4. Record the pair in the run manifest and in the project's compatibility
   record, not only in the chat.

### Dependency ownership

| Dependency | Owner | Pinned version | Import source | May the project bump it? |
|---|---|---|---|---|
| Example: RTOS | RTOS project | Tag | RTOS manifest | Only through an RTOS upgrade |
| Example: vendor SDK | SDK vendor | Tag | SDK manifest | Only through an SDK upgrade |
| Example: crypto library | Project | Tag | Project manifest | Yes, with a test run |

A dependency changes only through its owner. Imported manifests move as a
whole with the parent tag, never by editing inside the import.

### Pinning rules

- Tagged releases only in production manifests. Branches and commit hashes
  are experiment-scoped, with an owner and an expiry recorded.
- Commit the lockfile; two clean builds must produce the same binary hash.
- A pin without a readable version in the report is a finding.

### Version-aware API notes

Before using a flash, reset, or update API, check the release notes for the
recorded pair. Change classes to look for: callback signatures, renames,
blocking-to-async conversions, partition or image-format changes, credential
handling, and log routing. Bootloader versions count too: a bootloader upgrade
can change the image format, slot metadata, or the anti-rollback counter.

### Breaking-change log

| Version | Date | Changed | Migration action | Test re-run |
|---|---|---|---|---|
| X.Y.Z | YYYY-MM-DD | Short name of the change | What the code must do differently | Which test proves it |

## Flash and Update Path Fit

Be honest about what the target and toolchain can do. A stated limit is worth
more than a forced procedure.

| Target class | Fit | Path |
|---|---|---|
| Silicon with vendor probe support | native | Debug probe plus vendor flash algorithm |
| Silicon supported by an open-source flash driver | supported | Probe plus generic driver; read-back mandatory |
| Board that only exposes DFU or recovery mode | supported | USB DFU or recovery; slower, manual step |
| Bootloader-managed update | native | Signed image plus update client |
| Production-locked part with no recovery path | none | Key and recovery plan must exist before locking |
| Obsolete or unsupported toolchain | none | Migrate to a maintained toolchain or a supported release |

Escape-hatch hierarchy:

| Tier | Path | Cost | Production caveat |
|---|---|---|---|
| 1 | Vendor probe toolchain | Low | Vendor lock-in; verify the supported host and target list |
| 2 | Open-source probe stack | Medium | Board support may lag; pin the version |
| 3 | Bootloader DFU or recovery | Medium | Needs physical access unless the interface is exposed |
| 4 | Migrate to a supported toolchain, board revision, or vendor release | Project cost | Often the correct answer for a locked or obsolete part |

Negative capability statement: "This skill does not create a secure boot chain
and does not provide key custody - it exercises, verifies, and records what the
target implements."

## Update Client Architecture (OTA Path)

### Lifecycle order

1. Create the update client.
2. Register callbacks: update manifest, settings, and command/status.
3. Wait for connection.
4. Start application work and report versions.

Registration before connect is intended, not a race: callbacks fire after the
first sync. Callbacks run on the client thread, so shared state between a
callback and the application needs atomics for scalars or a mutex for structs.
Validate first, respond second, act third: a reset or reflash requested by a
command is scheduled after the response is sent.

### Update chain

1. Release check: compare the running version against the release channel's
   manifest.
2. Version compare: strict semantic ordering. Equal is not newer; build
   metadata is ignored; a prerelease sorts below its release; never compare
   version strings lexicographically.
3. Binary download: resumable transfer, per-chunk checks, full-image hash.
4. Flash: hand off to the bootloader or update manager.
5. Next-boot validation: the new image proves itself (self-test, watchdog,
   application heartbeat, connectivity) before confirmation.
6. Rollback: failed validation restores the prior confirmed image and reports
   a reason code; silent fallback is forbidden.

### Preconditions

- Partition-scheme check against the board's flash map: two image slots (or
  swap plus scratch), settings partition, bootloader reserve, and headroom for
  image growth. Do this before designing the client.
- TLS heap guard: measure the handshake peak with the real certificate chain,
  reserve headroom, and fail closed with a diagnosable error instead of
  running out of memory mid-download.
- No hardcoded token: credentials come from provisioning. A token in source,
  history, or committed configuration is a HIGH finding: rotate and remove.

### Integrity is not authorship

SHA-256 proves the bytes are intact and match what the sender intended;
anyone can compute a hash. Authorship is proven only by a signature that the
bootloader verifies against a provisioned public key. Report integrity and
authorship separately, and never present "hash verified" as "authentic".
Signing policy and key custody stay with the bootloader and security skills.

### Status reporting contract

Define before the first update campaign:

- Fields: current version per component, active slot, attempt counter, last
  result, reason code, and uptime.
- Cadence: on change, plus a heartbeat while the update is in progress.
- Channel, payload size, and retention.
- Backend truth and device truth are recorded separately; divergence blocks
  closure of the campaign.
- A send callback is not a receipt: status is "reported" only when the
  backend acknowledges it or a sequence audit proves delivery.
- A remote reset or flash command never bypasses local bench authority:
  expired, stale, or replayed commands are rejected, and after a STOP a fresh
  re-arm is required.

## Vendor Paths

| Target class | Build | Flash | Reset |
|---|---|---|---|
| Cortex-M via debug probe | arm-none-eabi-gcc | OpenOCD or J-Link | probe reset plus boot-log capture |
| DFU-capable MCU | arm-none-eabi-gcc | DFU-util over USB | USB re-enumeration check |
| Embedded Linux (MPUs) | yocto/buildroot or distro | U-Boot/TFTP or SD image | power-cycle via relay plus boot prompt |

## Deliverables

- Firmware binary with hash and build provenance, flash report with
  read-back evidence, boot log.

## Acceptance Criteria

- `validate_skill` passes; checklist gates all green; traceability complete.
- Binary hash recorded and matches the pre-check gate value downstream.
- Read-back verification evidence present for every flash.

## Acceptance

- All checklist gates pass; findings carry severity plus evidence plus action.

## Validation Procedure

1. `python skills/axiom-firmware-lifecycle/scripts/validate.py`.
2. Review checklist gates.
3. Human review for high/safety-critical risk levels.

## Common Failure Modes

- Flashing without read-back verification -> reject at review.
- Toolchain drift producing a new hash from unchanged source -> lock the toolchain.
- Unsigned production image without approved bypass -> block the campaign.

## Guardrails

- No secrets in files; no unsafe shell; no unvalidated paths; no network calls.
- Never claim certification or compliance from heuristic checks.

## Secure Boot Verification

Where the target implements secure boot (for example MCUboot or wolfBoot
class loaders), the campaign verifies the chain rather than assuming it:
signature verification succeeds for the attested image, version
anti-rollback rejects a downgraded image, the recovery image is present and
addressable, and debug ports sit in the production lock state. Any bypass
fused or jumpered for development is recorded as a finding with owner and
expiry; a silent bypass blocks the campaign.

## Update-Fault Validation

Firmware update paths are fault-injected before they are trusted: corrupt,
truncated, and wrong-key images must be rejected without bricking; power cut
during write must recover to a known-good slot (A/B discipline) with the
recovery evidenced by boot log plus version query. Storage, CPU, bus, and
OTP fault classes map to expected recovery states declared in advance; each
pair carries a security postcondition (no unsigned code executes, no secret
leaks into logs).

## Third-Party CVE Correlation

Inventory every third-party firmware component (RTOS, network stack,
crypto library, SDK blobs) with version pins, match against known CVE
feeds available to the project, and triage into blocker, major, or minor
buckets with the same determinism as static-analysis triage. Unpinned or
unknown-version components are findings, not passes.

## On-Target Test Invocation

Unit suites built for the host also run on target where the runner supports
it (pytest-embedded class flows): flash the test firmware, execute over the
console channel, collect results back into the same report format. Host and
target verdicts are recorded separately; divergence is a finding about the
hardware abstraction, never averaged away.

## Boundary End-Caps

- Lower end-cap: no flash without a reproducible build (source plus
  toolchain pinned, hash recorded) and a declared signing policy.
- Upper end-cap: flash report carries binary hash, read-back evidence, boot
  log, and provenance; downstream pre-checks gate on the hash.
- Out of scope: key ceremony management, HSM operations, and production
  line provisioning (policies are inputs; custody stays with the owner).

## Advanced V&V patterns (P1)

### Flash caching `[MEDIUM]`
Hash-based skip-reflash when the attested image is already present; invalidate
on hash mismatch or policy change.

### Panic/core-dump decoding `[HIGH]`
Automated backtrace decode on boot failure or crash; attach decoded trace to
the flash report and defect.

### Cloud emulation `[MEDIUM]`
QEMU encrypted-flash simulation for secure-boot and update-path validation
before hardware availability; promotion to physical target remains mandatory.

### Firmware provisioning in CI `[HIGH]`
Automated flash of attested firmware in CI before test stages; hash gated in
pre-check.

### Secure boot validation `[CRITICAL]`
eFuse timing checks, encrypted-flash simulation, voltage-glitch fault
injection against the secure-boot path; verify anti-rollback and recovery.

## Standards rule map (copyright-safe: IDs + clauses only)

| Rule ID | Standard clause | Intent (paraphrased) |
|---|---|---|
| FW-R1 | ISO 26262-6 Cl. 9 | Software verification incl. update paths |
| FW-R2 | NIST SP 800-193 | Platform firmware resiliency |

## References

- Authoritative standard identifiers listed in catalog; landing URLs only, no normative text.
- Cross-references: `axiom-validation-orchestrator`, `axiom-hw-interface-control`,
  `axiom-sil-hil-bridge`, `axiom-validation-levels`.

## Copyright-safe standards references

No normative text from any standard is reproduced here. Only rule identifiers,
clause numbers, applicability metadata, and project-authored interpretations
are stored; verification is against the cited edition.

### Rule ID -> clause map

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| firmware-reproducible-build | Project rule (no external standard cited) | HIGH |
| firmware-readback-verify | Project rule (no external standard cited) | CRITICAL |
| firmware-signing-policy | Project rule (no external standard cited) | CRITICAL |
| firmware-hash-attestation | Project rule (no external standard cited) | HIGH |
| firmware-deterministic-reset | Project rule (no external standard cited) | MEDIUM |
| firmware-update-fault-injection | Project rule (no external standard cited) | HIGH |
| firmware-cve-correlation | Project rule (no external standard cited) | MEDIUM |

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
| firmware-reproducible-build | HIGH |
| firmware-readback-verify | CRITICAL |
| firmware-signing-policy | CRITICAL |
| firmware-hash-attestation | HIGH |
| firmware-deterministic-reset | MEDIUM |
| firmware-update-fault-injection | HIGH |
| firmware-cve-correlation | MEDIUM |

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
