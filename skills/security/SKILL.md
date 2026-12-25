---
name: security
description: >
  Threat modeling, secure boot, crypto inventory, fuzzing, SBOM/CVE watch. Use
  when hardening products or answering security requirements.
version: 1.2.1
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.security
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: [axiom-threat-model, axiom-vehicle-cybersecurity]
  checklists: [checklists/security-checklist.md]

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
# Security skill

Product security for connected embedded systems: threat modeling, secure boot
and update, cryptography selection, hardening, vulnerability management, and
the evidence that supports EU Cyber Resilience Act (CRA), UNECE R155/R156,
IEC 62443, and SESIP-style claims.

## 1. Purpose and scope

**Purpose.** Ship devices that resist realistic attackers: authenticated boot,
signed updates, least-privilege runtime, and a monitored vulnerability posture
from first customer ship through end of support.

**In scope.** Threat modeling (STRIDE per interface), secure-element/TEE use,
secure boot chains (with `bootloader`, `embedded-linux` S6), cryptography
selection and key lifecycle, hardening baselines, SBOM/CVE monitoring, incident
response and coordinated disclosure.

**Non-goals.** Functional safety (see `safety` -- coordinate, don't conflate)
and cloud-backend security beyond the device interface. Ends at a maintained,
monitored device security posture with evidence. Compliance frameworks are
cited by identifier; this skill stores applicability metadata and Axiom's own
interpretations, never normative text.

## 2. Normative sources (high confidence)

| # | Standard | Version / status | Clause / scope | Source |
|---|----------|------------------|----------------|--------|
| 1 | UNECE R155 / R156 | In force (2021; R155 01-series updates) | Cyber security management and software-update management for vehicles | `https://unece.org/transport/documents/2021/03/standards/un-regulation-no-155-cyber-security-and-cyber-security` |
| 2 | IEC 62443 | 62443-3-3:2013, 62443-4-1:2018, 62443-4-2:2019 | Industrial automation security: system requirements, secure development, component requirements | `https://www.isa.org/standards-and-publications/isa-standards/isa-standards/isa-iec-62443-series-of-standards` |
| 3 | NIST SP 800-193 | Rev. 1 (2024) | Platform firmware resiliency: protection, detection, recovery | `https://csrc.nist.gov/pubs/sp/800/193/r1/final` |
| 4 | SESIP / PSA Certified | Current assurance methodologies | IoT component security evaluation profiles | `https://www.sesip.levels.io/` |

## 3. Threat modeling rules

1. **Model per interface.** Every external interface (network, BLE, USB,
   debug, OTA, physical) gets STRIDE analysis with trust boundaries drawn;
   unmodeled interfaces are review findings.
2. **Rank by impact x exposure.** Safety-impacting threats coordinate with the
   `safety` HARA; remotely-exploitable + safety-impacting threats top the
   mitigation backlog.
3. **Abuse cases as requirements.** Each accepted threat yields security
   requirements with verification methods (pen test, fuzz, code review) traced
   in the matrix -- threats without derived requirements are wishes.
4. **The update channel is an interface.** Model who can supply an image,
   what is verified, and what happens when verification fails. Transport
   integrity alone never answers image authenticity. The full method lives in
   `axiom-security-threat-model`.

## 4. Technical baseline

1. **Secure boot + signed updates.** Verify-before-jump (`bootloader` S3),
   anti-rollback, offline production keys with rotation drills -- no exceptions
   for development variants that can reach customers.
2. **Cryptography.** Named algorithms with parameters (e.g. ECDSA-P256,
   AES-256-GCM, X25519); no custom ciphers, no hardcoded keys, no ECB mode;
   keys in secure storage (secure element/OTP/TEE), unique per device.
3. **Hardening.** Follows `embedded-linux` S7 on Linux targets; on MCU targets:
   readout protection enabled, debug interfaces locked or authenticated,
   unused peripherals clock-gated, stack guards and MPU regions on.
4. **Fuzz the parsers.** Every external-input parser (protocol decoders, image
   parsers, AT/command handlers) runs under a coverage-guided fuzzer in CI
   with a corpus seeded from field captures.

### Seven-control update audit matrix

Every update design is audited against seven controls. A control is either
evidenced or missing; there is no "partially secure".

| Control | Question it answers | Acceptable evidence | Rejected as evidence |
|---|---|---|---|
| Image authenticity | Is the running image the one we signed? | Signature verification log on a unit; tampered image rejected | Checksum; hash of the payload only |
| Boot-chain integrity | Does every stage verify the next from an immutable root? | ROM rejects an unsigned image; fused digest readout | "Secure boot enabled" in a config file |
| Key custody | Can anyone but us sign? | HSM/offline ceremony record; jig logs unit ids only | Key material in NVS or firmware source (reject outright) |
| Rollback protection | Can an attacker install an older image? | Downgrade attempt rejected on a unit; counter read back | A version string with no one-way counter |
| Recoverability | Does a failed update leave a bootable device? | Power-loss matrix; recovery test with a signed image | "Dual slot enabled" |
| Transport integrity | Is the image authenticated end to end? | TLS with certificate validation plus signature after transport | TLS alone; CRC alone |
| Provisioning discipline | Was each unit provisioned once, correctly, and recorded? | Per-unit record: id, digest, date, readout/debug-lock verification | "The factory handles it" |

Rejection rules:

- Key material stored in plain NVS or in firmware source is an automatic
  reject, not a checklist tick.
- An untested rollback is not a control; it is a claim.
- A control backed only by configuration is recorded as MISSING until
  hardware evidence exists.

### Leverage order

When an update design must be improved under time pressure, spend effort in
this order:

1. Hardware root of trust.
2. Whole-image signature.
3. One-way version counter.
4. Key custody (HSM or offline; the build agent holds no private key; the
   programming jig logs unit ids, never keys).
5. Recovery that does not weaken 1-4 (recovery images are still signed; a
   "factory mode" accepting unsigned images is a permanent bypass).

Nothing lower in the list compensates for a missing item above it.

### Rollback record per unit

Each fleet update keeps one row per unit: current version, target version,
signature verified, boot accepted, rollback executed, unit id. Without that
record a rollback claim is an anecdote. Rows are retained with the release
evidence and reviewed when a rollback rate is questioned.

### Provisioning sequence

1. Generate the signing key offline or in an HSM; never on a build agent.
2. Fuse/burn the public digest once per unit and record it against the unit
   id.
3. Verify readout protection and debug lock after provisioning.
4. Verify first boot accepts a signed image and rejects an unsigned one.
5. Verify the version counter rejects a lower version.
6. Document the recovery path for a unit that fails to boot after an update.

Provisioning that is not recorded per unit is not provisioning; it is a hope.

### Credential posture

Pre-shared keys are for development and demos only; production uses
certificate-based identity provisioned through the settings subsystem or a
manufacturing flow. Secrets are never hardcoded in source, image, or logs. The
working procedure lives in `axiom-security-best-practices`.

## 5. Lifecycle and disclosure

1. **SBOM + CVE watch.** SPDX SBOM per release (`embedded-linux` S7); automated
   CVE monitoring with SLA-based triage; documented waivers carry expiry dates.
2. **Coordinated disclosure.** Published contact, response SLAs, and a
   patch-delivery path via the OTA mechanism -- tested before the first
   incident, not invented during it.
3. **EOL security.** End-of-support date communicated; devices beyond support
   fail safe (function without cloud) and the residual-risk statement is
   recorded.
4. **Compliance framing.** The EU Cyber Resilience Act (CRA) makes patchability
   a product obligation, so the update path is a compliance driver, not only an
   engineering convenience. UNECE R155/R156 apply to automotive cyber security
   and software-update management. Record identifiers, applicability, and
   Axiom's interpretation; never reproduce the normative text.

## 6. Release gates (blocking, human review for safety-adjacent changes)

1. Threat model covers all interfaces with derived, traced requirements.
2. Secure boot + signed update + anti-rollback demonstrated on hardware.
3. Seven-control update matrix complete: every control evidenced or an
   approved deviation recorded.
4. Crypto inventory reviewed: algorithms, key storage, per-device uniqueness.
5. No default or shared key in a production image; provisioning record exists
   per unit.
6. Fuzz harnesses green on all external parsers; findings triaged.
7. SBOM generated; CVE posture clean or waiver-documented.
8. Disclosure process published; EOL date recorded.

## 7. Verification of this skill (Phase 4 gate)

- Security claims cite standards with number + version + URL (S2).
- Safety-impacting threats coordinated with `safety`, never siloed (S3.2).

Evidence vocabulary -- separate what was measured from what was designed:

| Status | Meaning |
|---|---|
| MEASURED | Observed on hardware with a recorded instrument or log |
| DATASHEET | Stated by a vendor document, not observed |
| DESIGN | Present in configuration or design documents only |
| NOT RUN | Planned test not executed; reason recorded |
| BLOCKED | Cannot proceed; dependency named |
| UNVERIFIED | Claim exists without evidence; never reported as PASS |

A control is reported as present only with MEASURED evidence; everything else
is reported with its actual status.

## Copyright-safe standards references

No normative text from any standard is reproduced here. Only rule identifiers,
clause numbers, applicability metadata, and project-authored interpretations
are stored; verification is against the cited edition.

### Rule ID -> clause map

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| security-threat-model-per-interface | IEC 62443-3-2:2020 Cl. 6 (risk assessment) / UNECE R155 Annex 5 | HIGH |
| security-abuse-case-requirements | IEC 62443-4-1:2018 Cl. 8 (secure design) | HIGH |
| security-secure-boot-signed-update | NIST SP 800-193 Rev. 1 (protection) | CRITICAL |
| security-crypto-selection | IEC 62443-4-2:2019 CR 4.3 / NIST SP 800-193 | HIGH |
| security-hardening-baseline | IEC 62443-4-2:2019 (component requirements) | MEDIUM |
| security-fuzz-external-parsers | IEC 62443-4-1:2018 (verification) | MEDIUM |
| security-sbom-cve-watch | UNECE R156 / IEC 62443-4-1:2018 | MEDIUM |
| security-coordinated-disclosure | ISO/IEC 29147 (vulnerability disclosure) | MEDIUM |
| security-seven-control-matrix | Project rule (no external standard cited) | HIGH |
| security-leverage-order | Project rule (no external standard cited) | HIGH |
| security-rollback-record | Project rule (no external standard cited) | HIGH |
| security-provisioning-sequence | Project rule (no external standard cited) | CRITICAL |
| security-credential-posture | Project rule (no external standard cited) | HIGH |
| security-default-key-rejection | Project rule (no external standard cited) | CRITICAL |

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
| security-threat-model-per-interface | HIGH |
| security-abuse-case-requirements | HIGH |
| security-secure-boot-signed-update | CRITICAL |
| security-crypto-selection | HIGH |
| security-hardening-baseline | MEDIUM |
| security-fuzz-external-parsers | MEDIUM |
| security-sbom-cve-watch | MEDIUM |
| security-coordinated-disclosure | MEDIUM |
| security-seven-control-matrix | HIGH |
| security-leverage-order | HIGH |
| security-rollback-record | HIGH |
| security-provisioning-sequence | CRITICAL |
| security-credential-posture | HIGH |
| security-default-key-rejection | CRITICAL |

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
