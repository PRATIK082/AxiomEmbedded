# HSM and Secure Element Readiness Review: <device or platform>

Authorized by: <name, role, approval reference and date>
Rules of engagement: <engagement reference and HSM fixture constraints>
Rework authorization: <not requested, or reference and approved scope>

## Scope and Authorization

- Target device, secure element or HSM family: <identifier and revision>
- Firmware and boot stages in scope: <ROM, bootloader, HSM firmware, TEE, app>
- Interfaces reviewed: <debug, I2C/SPI, secure boot, secure update, provisioning>
- Bench and fixture limits: <what can and cannot be tested>
- Key handling: <bench keys only, secure store, destruction plan>

## Methodology

Review design evidence, supplier validation identifiers, configuration and
bench observations. Use project-authored tests and clause maps; do not copy
normative standards text. Mark each claim verified, partial, unverified or not
applicable. Reference NIST SP 800-115 and ISO/SAE 21434 for traceability.

## Findings

| ID | Area | Expected control | Evidence | Status | Severity |
|---|---|---|---|---|---|
| HWR-001 | Trust anchor | Immutable root of trust | <hash or doc> | partial | high |

Cover with severity critical, high, medium, low or informational:

- Root of trust provenance, secure boot chain and failure policy.
- Debug lifecycle, authentication, unlock authorization, relock and audit.
- Key generation, provisioning, storage isolation, access rights, backup,
  rotation, revocation and zeroization.
- Secure boot, measured boot, attestation, secure update and anti-rollback.
- Secure diagnostics and authenticated interfaces.
- Randomness, tamper response, side-channel and fault-resistance evidence.
- HSM firmware and driver CVE exposure and update path.
- Production provisioning separation from test and lab keys.

## HSM and Secure Element Assessment

Summarize readiness by lifecycle phase: provisioning, normal operation, update,
RMA and decommission. List evidence observed, evidence missing and items for
supplier or qualified lab confirmation. Do not claim certification, FIPS
validation or regulatory compliance from this review.

## Detection and Anti-Tamper

Record how boot failures, debug unlock attempts, signature failures, key
errors, tamper events, counter anomalies and zeroization events are logged,
protected and monitored.

## Safety and Legal Boundaries

- Fixtures follow the vendor key ceremony and lock policy.
- No production keys, customer secrets or live credentials are used.
- Destructive lifecycle changes require separate written approval.
- Results are readiness evidence only, not a compliance certificate.

## Future HSM Extension Hooks

- Key ceremony and provisioning operations skill.
- HSM certification and attack-potential evidence skill.
- Side-channel and fault-injection laboratory program.
- Vehicle or platform-wide SecOC key lifecycle skill.
- Secure OTA and hardware-backed rollback verification skill.

## Deliverables

- HSM and secure element readiness review
- Evidence index with hashes
- Gap register with owners and target dates

## Acceptance Criteria

- Every HSM area is verified, partial, unverified or not applicable.
- Gaps have severity, owner and closure evidence.
- Reviewer sign-off is recorded and no unsupported compliance claim remains.
