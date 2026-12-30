# HSM and Secure Boot in Vehicle Security Assessments

This reference frames HSM, secure element and secure boot review for the
vehicle security skill. It records readiness evidence and gaps. It is not a
certification program and does not reproduce normative standards text.

## Components in scope

- HSM or secure element providing key storage, crypto services and secure
  boot assistance.
- SHE-style secure hardware extension for symmetric key slots and counter
  management.
- EVITA-style automotive security modules, with protection levels tied to the
  deployed hardware and firmware.
- TPM or TEE on an MPU or MPU-like platform, including measured boot and
  trusted applications.
- Immutable ROM and staged bootloader chain that anchors verification.

## Evidence checklist

### Trust chain and secure boot

- Root key and boot key provisioning records; key ownership and rotation.
- Each boot stage verifies the next stage before execution.
- Failure policy is fail-safe and observable; no unauthenticated debug or
  recovery bypass remains in provisioned state.
- Version counters or anti-rollback state are monotonic and protected.
- Recovery images follow the same verification policy as boot images.

### Debug and lifecycle

- Lifecycle states are defined and testable: open, restricted, provisioned,
  locked, RMA or decommission.
- Debug unlock requires an authorized challenge-response or signed token and
  cannot be enabled by a simple pin or unauthenticated command.
- Unlock and relock events are logged and visible in telemetry.
- Test and development policies are separated from production policy.

### Keys and provisioning

- Key generation occurs in the secure boundary or through an approved key
  ceremony; private or symmetric keys are never exported in plaintext.
- Key slots, access rights and counter usage match the security concept.
- Provisioning, backup, rotation, revocation and zeroization are documented
  and have owners.
- Tamper or decommission triggers zeroization according to policy.
- No test keys or shared lab secrets appear in a production image.

### Secure diagnostics, SecOC and update

- Secure diagnostic authentication and authorization enforce session,
  freshness and access-control requirements.
- Security access lockout, attempt counters and timeout behavior are tested.
- SecOC freshness counters and key distribution resist replay and rollback.
- Update manifests are signed, verified before installation and bound to the
  target hardware and version policy.
- Update failure, power loss and rollback leave the system recoverable.

### Side channel, fault and tamper

- Record whether the supplier has evidence for side-channel and fault
  resistance claims; do not infer it from a checklist.
- Identify available tamper inputs, shields, sensors and response policy.
- Record lab test limits and any plan to run glitch or power-analysis work
  through `axiom-hardware-security` with separate authorization.

## Readiness status vocabulary

Use one status per area: `verified` (evidence observed in scope), `partial`
(some evidence, gaps remain), `unverified` (claim exists without evidence) or
`not applicable` (component absent, with rationale). Severity uses critical,
high, medium, low or informational. A missing secure boot check or debug lock
in provisioned state is normally at least high until compensating controls
and an owner decision are recorded.

## Future HSM extension hooks

This skill intentionally leaves room for deeper HSM skills:

- Key ceremony and provisioning operations with dual control and audit.
- HSM certification and attack-potential evidence review using identifiers
  and project-authored interpretations.
- Side-channel and fault-injection laboratory campaigns.
- Vehicle-wide SecOC key lifecycle and key distribution operations.
- Secure OTA and recovery verification with hardware-backed rollback policy.
- HSM firmware supply chain, CVE correlation and patch verification.

When those skills exist, link them from the engagement plan and split the
scope so this skill keeps the vehicle-level assessment method while the HSM
skill owns specialized test procedures.
