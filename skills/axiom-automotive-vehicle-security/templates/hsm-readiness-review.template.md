# HSM and Secure Boot Readiness Review: <ECU or platform>

Authorized by: <name, role, approval reference and date>
Rules of engagement: <engagement reference and HSM fixture constraints>

## Scope and Authorization

- Target ECU, secure element or HSM family: <identifier and revision>
- Boot stages in scope: <ROM, bootloader, HSM firmware, application>
- Interfaces reviewed: <debug, SecOC, diagnostics, OTA, key provisioning>
- Bench and fixture limits: <what can and cannot be tested>
- Key material handling: <bench keys only, secure store, destruction plan>

## Methodology

Review design evidence, configuration, certificates of conformance owned by the
supplier and bench observations. Use project-authored tests and clause maps;
do not copy normative standards text. Record every claim as verified, partial,
unverified or not applicable.

## Trust Chain Findings

| ID | Area | Expected control | Evidence | Status | Severity |
|---|---|---|---|---|---|
| HSM-001 | Trust anchor | Immutable root of trust | <hash or doc> | partial | high |

## Findings

Cover these areas and record gaps with severity critical, high, medium, low or
informational:

- Secure boot signature verification, revocation and failure fallback.
- Debug lifecycle and authentication, including unlock authorization.
- Key provisioning, storage isolation, backup, rotation, revocation and
  zeroization.
- Secure diagnostics and authenticated diagnostic sessions.
- SecOC freshness counters and key distribution.
- Secure OTA, anti-rollback counters and recovery behavior.
- Randomness, attestation, tamper response and fault/side-channel evidence.
- HSM firmware version, CVE status and update path.

## HSM and Secure Boot Readiness

Summarize readiness by lifecycle phase: provisioning, normal operation, update,
RMA or decommission. List what evidence exists, what is missing and what must
be confirmed by the supplier or a qualified lab. Do not claim certification,
FIPS validation or compliance from this review. Reference ISO/SAE 21434 and
UNECE R155 for traceability.

## Detection and Monitoring

Record how boot failures, debug unlock attempts, signature failures, key
errors, tamper events and rollback attempts are logged and monitored.

## Safety and Legal Boundaries

- Bench fixtures follow the vendor key ceremony and lock policy.
- No production keys, customer secrets or real vehicle credentials are used.
- Destructive lifecycle changes require separate written approval.
- Results are readiness evidence only, not a compliance certificate.

## Future HSM Extension Hooks

- Key ceremony and provisioning skill.
- HSM certification evidence and attack-potential assessment.
- Side-channel and fault-injection laboratory program.
- SecOC key management and vehicle-wide key lifecycle.
- Secure OTA and recovery deep verification.

## Deliverables

- HSM and secure boot readiness review
- Evidence index with hashes
- Gap register with owners and target dates

## Acceptance Criteria

- Every HSM area is marked verified, partial, unverified or not applicable.
- Gaps have severity, owner and closure evidence.
- Reviewer sign-off is recorded; no unsupported compliance claim remains.
