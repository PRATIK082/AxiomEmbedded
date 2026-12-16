---
name: bootloader
description: >
  Verify-before-jump boot, A/B slots, anti-rollback, key custody. Use when
  building secure updateable bootloaders.
version: 1.2.1
domains: [all]
platforms: [mcu, mpu, soc]

axiom:
  dotted_name: axiom.legacy.bootloader
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: [axiom-embedded-firmware-bringup]
  checklists: [checklists/bootloader-checklist.md]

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
# Bootloader skill

First-stage and update-capable bootloaders for MCU/MPU targets: verified boot
chains, in-field update with atomic switch and rollback, and recovery paths
that survive power loss at any instant.

## 1. Purpose and scope

**Purpose.** Own the first code that runs: hardware init, image verification,
and a fail-safe update mechanism so no released device can be bricked from
software. The bootloader is the product's trust anchor; the update path it
exposes is the security boundary everything above it inherits.

**In scope.** ROM/FSBL/SSBL staging, image formats and slots (A/B, trial/
permanent), signature verification, anti-rollback, recovery/UART-USB fallback,
watchdog-guarded boot, signed-image tooling, and update-agent protocol design.

**Non-goals.** Application firmware (see `bare-metal`, `mcu`) and server-side
OTA fleet management. Ends at a verified jump to the application with the
update story proven on hardware.

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | NIST SP 800-193 Platform Firmware Resiliency | Rev. 1 (2024) | Protection, detection, recovery of platform firmware | `https://csrc.nist.gov/pubs/sp/800/193/r1/final` |
| 2 | U-Boot verified boot | Current (FIT signatures, dm-verity root) | Reference verified-boot implementation for MPU stages | `https://docs.u-boot.org/en/latest/usage/secure_boot.html` |
| 3 | MCUboot | Current (Apache 2.0 OSS bootloader) | Image slots, swap modes, signed update reference design | `https://docs.mcuboot.com/` |

## 3. Boot chain rules

The chain is only as strong as its first link, and every link is a decision
point with an explicit rule.

1. **Root of trust in immutable hardware.** The first code to run is ROM (or
   an equivalent immutable stage), and it verifies the next stage against a
   digest fused into one-time hardware. The public-key digest is burned once
   per unit at provisioning and recorded against the unit id. A key or digest
   held in rewritable flash protects nothing: whoever can write flash can
   replace it.
2. **Verify before jump.** Every stage verifies the next (hash at minimum,
   signature where keys exist) before transferring control. The application
   vector table and entry are sanity-checked (range, alignment, stack pointer
   in RAM) -- a corrupt image never gets control.
3. **Signature over the whole image.** Header, payload, and metadata are
   covered by one signature. A checksum, or a hash of the payload alone,
   detects corruption but not an attacker who edits the header to point at a
   different payload or rewrites metadata. A stage that fails verification is
   rejected before any of it executes.
4. **Watchdog from reset.** Independent watchdog armed before any
   unbounded wait (flash erase, UART autobaud, USB enumeration); a hung
   bootloader resets into a known state instead of hanging the line.
5. **Recovery always reachable.** A hardware-forced recovery path (button
   combo, double-tap reset into UF2/DFU/UART loader) exists that no software
   update can erase -- ROM-based where the silicon offers it.

Decision rules:

- If the SoC has a boot ROM with secure boot, use it; do not write your own
  first stage.
- If no hardware root of trust exists, record it as residual risk and do not
  call the design secure.
- If a stage cannot be verified, it does not run.

## 4. Update protocol

1. **Atomic switch, dual slot.** A/B slots (or swap with scratch) plus a
   confirmation step: the new image boots as *trial*, runs self-test, then
   marks *permanent*. Power loss at any point leaves a bootable image.
2. **Test-then-confirm.** The application confirms the image only after its
   self-tests pass or a successful cloud handshake completes; an image that
   crashes, is reset by the watchdog, or never reaches the server is not
   confirmed. If the image is unconfirmed at the next boot, the bootloader
   reverts to the previous known-good image. Confirmation is a deliberate
   act, never a default.
3. **Upgrade-only configuration.** The bootloader is built to refuse images
   that are not newer. The version lives in a one-way counter the application
   cannot rewrite (OTP, a protected counter, or the bootloader's own region).
   Secure boot without anti-rollback happily boots last year's vulnerable
   image.
4. **Strict semantic-version gate.** The release pipeline and the device both
   compare versions as semantic versions (major.minor.patch). Build metadata
   never orders releases; an equal version is refused unless a same-version
   re-release is explicitly signed and recorded; a downgrade is an explicit,
   signed, audited operation, never the side effect of a mistyped version.
5. **Transport integrity.** Management/serial transports (a device
   management protocol over UART, USB, BLE, or UDP, or a vendor serial
   loader) carry the image; they are not a trust boundary. TLS with
   certificate validation protects the channel, the image signature protects
   the content. CRC catches corruption, the signature catches malice -- both,
   always, and verification happens after transport no matter how the bytes
   arrived.
6. **Power-loss testing.** The release campaign cuts power at every phase
   (download, verify, swap, confirm, revert) on hardware; each case boots to a
   working image. Untested phases are release blockers.

Failure modes to check for:

- Update accepted but never confirmed, yet kept -> the revert path is
  missing.
- Version counter writable by the application -> treat as no anti-rollback.
- Signature checked over payload only -> a header swap boots an attacker
  payload.
- Interrupted swap bricks the unit -> the power-loss matrix is incomplete.
- Recovery accepts unsigned images -> permanent bypass, not a recovery path.
- Two slots of different size -> the swap fails only on the last unit tested.

## 5. Key management posture

- **Production signing keys offline or in an HSM.** The build agent holds no
  private key: CI either signs through an HSM-backed service or consumes an
  already-signed artifact. A private key on a build machine is a leaked key
  waiting for a log line.
- **Never ship default keys.** Sample and vendor keys are public. A
  "development" key that can reach a customer unit is a production key whose
  private half is public. Development keys are named as such, rejected by
  production builds, and retired before the first shipped unit.
- **Provisioning jig.** Burns the public digest once per unit, logs unit id,
  digest, and date, and never logs the private key or a shared secret. If the
  jig can sign, it is a signing authority and gets HSM treatment.
- **Signed-image tooling.** ECDSA-P256 is the default for constrained MCUs;
  RSA-2048/3072 where the silicon or a legacy verifier requires it. The image
  header records signature type, digest algorithm, and key id; the release
  manifest records the same so a unit can be traced to the key that signed it.
- **Crypto library, not crypto code.** Use a maintained cryptography library
  for hashing, signature verification, and key handling. The bootloader's
  crypto surface stays small: verify, compare, unwrap. No key generation on
  device and no hand-rolled primitives.
- **Rotation and revocation.** A key id in the image lets two keys be
  trusted during a rotation window. The rotation and revocation procedure is
  written and drilled before the first production signing -- a rehearsal, not
  a paragraph written during the incident.

## 6. Release gates (blocking)

1. Root of trust: fused digest verified by ROM on hardware; a provisioning
   record exists per unit id.
2. Verify-before-jump on every stage with entry sanity checks.
3. Whole-image signature verified; unsigned and header-tampered images
   rejected on a unit.
4. Trial/permanent slot discipline with self-test confirmation; an
   unconfirmed image reverts.
5. Upgrade-only enforced and tested with a real downgrade attempt; the
   application cannot rewrite the version counter.
6. Strict semantic-version gate green in the release pipeline.
7. Recovery path demonstrated from a deliberately corrupted application,
   with a signed recovery image.
8. Power-loss matrix green on hardware (S4.6).
9. Key custody, rotation, and revocation documented and drilled; no default
   key in the production image.

## 7. Verification of this skill (Phase 4 gate)

- No update path can brick: proven by test (S4.6, S6.8), not by argument.
- Keys and trust anchors reviewed per `security` policy.

Evidence vocabulary -- a claim is only as strong as its evidence:

| Claim | Minimum evidence |
|---|---|
| Root of trust | Fused digest readout + ROM rejects an unsigned image on a unit |
| Whole-image signature | Signed image accepted; header-modified image rejected |
| Anti-rollback | Lower-version image rejected; counter read back unchanged |
| Atomic swap | Power-loss matrix result per phase |
| Test-then-confirm | Unconfirmed image reverts; confirmed image persists |
| Key custody | HSM/offline ceremony record; jig log shows unit ids only |
| Recovery | Corrupted unit recovered with a signed recovery image |

A configuration file is not evidence. A single passing unit is not a
production capability.

## Copyright-safe standards references

No normative text from any standard is reproduced here. Only rule identifiers,
clause numbers, applicability metadata, and project-authored interpretations
are stored; verification is against the cited edition.

### Rule ID -> clause map

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| bootloader-verify-before-jump | NIST SP 800-193 Rev. 1 (protection) | CRITICAL |
| bootloader-watchdog-from-reset | NIST SP 800-193 Rev. 1 (protection) | HIGH |
| bootloader-recovery-reachable | NIST SP 800-193 Rev. 1 (recovery) | CRITICAL |
| bootloader-atomic-switch | NIST SP 800-193 Rev. 1 (recovery) | CRITICAL |
| bootloader-anti-rollback | NIST SP 800-193 Rev. 1 (protection) | CRITICAL |
| bootloader-transport-integrity | NIST SP 800-193 Rev. 1 (protection) | HIGH |
| bootloader-power-loss-testing | NIST SP 800-193 Rev. 1 (detection/recovery) | HIGH |
| bootloader-key-custody | NIST SP 800-193 Rev. 1 (protection) | CRITICAL |
| bootloader-root-of-trust | NIST SP 800-193 Rev. 1 (protection) | CRITICAL |
| bootloader-whole-image-signature | NIST SP 800-193 Rev. 1 (protection) | CRITICAL |
| bootloader-test-then-confirm | NIST SP 800-193 Rev. 1 (recovery) | HIGH |
| bootloader-upgrade-only | NIST SP 800-193 Rev. 1 (protection) | CRITICAL |
| bootloader-semver-gate | NIST SP 800-193 Rev. 1 (protection) | HIGH |
| bootloader-provisioning-discipline | NIST SP 800-193 Rev. 1 (protection) | CRITICAL |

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
| bootloader-verify-before-jump | CRITICAL |
| bootloader-watchdog-from-reset | HIGH |
| bootloader-recovery-reachable | CRITICAL |
| bootloader-atomic-switch | CRITICAL |
| bootloader-anti-rollback | CRITICAL |
| bootloader-transport-integrity | HIGH |
| bootloader-power-loss-testing | HIGH |
| bootloader-key-custody | CRITICAL |
| bootloader-root-of-trust | CRITICAL |
| bootloader-whole-image-signature | CRITICAL |
| bootloader-test-then-confirm | HIGH |
| bootloader-upgrade-only | CRITICAL |
| bootloader-semver-gate | HIGH |
| bootloader-provisioning-discipline | CRITICAL |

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

## Workflow

Follow the lifecycle and verification steps in this skill; record evidence per the applicable schema.

## Acceptance

All applicable release gates in this skill are satisfied and recorded with human approval where required.
