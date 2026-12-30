# HSM and Secure Element Assessment

This skill is original AxiomEmbedded content. This reference guides readiness
review of hardware security modules, secure elements, secure subsystems, TPMs,
TEEs and secure boot chains on authorized bench devices. It records evidence
gaps and remediation needs; it never certifies compliance.

## Scope Checklist

- Identify the security component: HSM, SHE-compatible element, secure
  subsystem, TPM, TEE, ROM-based root of trust or external secure element.
- Record firmware, boot ROM and driver revisions with hashes.
- List exposed interfaces: debug, control, provisioning, secure boot, update,
  attestation and tamper signals.
- Confirm lifecycle state and ownership model of each key slot.
- Define bench keys, fixture limits and key destruction plan.

## Trust Anchor and Secure Boot

Verify the immutable or protected root of trust provenance, boot chain
measurement or signature verification, key selection, revocation path and
failure policy. Negative checks must show that modified, unsigned or older
images fail closed, roll back safely and log the event. Confirm debug
authentication cannot bypass boot verification and that test keys are not
accepted in production state.

## Lifecycle and Debug Authentication

Review provisioning, provisioned, debug, update, RMA and decommission states.
Verify that each state transition requires authorization, that unlock uses
challenge-response or signed approval, that relock is possible and audited
and that fuses or lifecycle registers match the provisioning record. Attempts
to force an earlier state or unlock through alternate pins must be denied and
logged.

## Key Management and Isolation

- Key generation inside the security boundary and quality of randomness.
- Provisioning separation: lab keys, production keys and per-device keys.
- Storage isolation and access policies per key slot and user.
- Non-exportability of secret keys and policy for wrapping or importing keys.
- Rotation, revocation, backup policy and zeroization on RMA or decommission.
- Monotonic counters and anti-rollback state integrity.

Negative checks attempt unauthorized export, use of a key from the wrong
context and an unsupported zeroization path. Record denial, log coverage and
confirmation that key material was not exposed.

## Attestation, Tamper and Physical Protections

Review measured boot or attestation evidence format, freshness, verifier trust
and failure handling. Check tamper response: sensors, voltage and clock
monitors, mesh or case switches, alarm persistence and zeroization triggers.
Review available evidence for side-channel and fault-resistance claims without
overstating a bounded lab test. Link glitch and trace work to the dedicated
side-channel and fault-injection categories.

## Firmware, Update and Vulnerability Management

Record HSM or secure element firmware version, driver version and update
mechanism. Check signed update verification, anti-rollback, recovery and
downgrade policy. Review public vulnerability exposure for the exact part and
firmware revision, confirming whether fixes are available and deployable. Do
not paste exploit details into the report; state exposure, evidence and
remediation path.

## Readiness Verdict

For each area mark verified, partial, unverified or not applicable. Link
evidence hashes and open gaps with severity, owner and closure criteria.
Certification claims such as FIPS validation, Common Criteria or EVITA level
require qualified laboratory evidence and are out of scope for this bench
review.

## Future HSM Extension Hooks

The following hooks reserve extension points for planned HSM skills. They are
not implemented here:

| Hook | Future skill focus | Interface from this skill |
|---|---|---|
| hsm-key-ceremony | Key generation, injection and audit | Key provisioning findings |
| hsm-certification-evidence | Validation and attack-potential evidence | Readiness gaps and hashes |
| hsm-side-channel-lab | Formal leakage and glitch program | Trace and glitch matrix |
| hsm-secoc-lifecycle | Vehicle and platform key lifecycle | Vehicle security assessment |
| hsm-secure-update | Hardware-backed rollback and recovery | OTA and update findings |
| hsm-lifecycle-operations | RMA, decommission and zeroization | Lifecycle state findings |

When those skills are authored, link them symmetrically in the catalog and
narrow this review to readiness and integration checks.
