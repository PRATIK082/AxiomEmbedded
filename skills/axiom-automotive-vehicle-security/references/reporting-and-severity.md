# Reporting and Severity Guidance

Reports must be usable by engineering, safety and management readers without
hiding uncertainty. Keep raw evidence in the secure store and reference hashes
in the report.

## Severity model

Use one of five levels and document the rationale for each finding:

- critical: safety-critical compromise, bypass of the secure boot root of
  trust in production, or remote control with high impact and low complexity.
- high: meaningful unauthorized control, key or credential exposure, debug
  unlock, or secure boot/HSM gap in provisioned state without compensating
  control.
- medium: bounded unauthorized action, degraded detection, replay with
  significant preconditions, or information exposure useful to an attacker.
- low: limited impact with strong preconditions, defense-in-depth gap or
  hardening issue.
- informational: observation, positive control result or documentation note.

Adjust severity with safety impact, exposure, access required, exploitability
and recoverability. A tool-reported anomaly without impact evidence stays an
observation until validated on the bench.

## Finding record fields

- ID, title, severity and status (open, fixed, accepted risk, false positive).
- Affected asset, firmware version and interface.
- Preconditions, safety level and authorization reference.
- Expected secure result versus observed result.
- Evidence reference and hash, sanitized excerpt.
- Detection mapping and observed detection result.
- Remediation guidance, owner and retest status.
- Deviation or exception reference when applicable.

## Report structure

1. Executive summary and release recommendation.
2. Scope, authorization and limitations.
3. Method and tools with versions.
4. Results by category with positive and negative outcomes.
5. Findings and observations with severity.
6. HSM and secure boot readiness summary.
7. Detection coverage and gaps.
8. Open items, deviations and owner actions.
9. Evidence index and run manifest reference.

## Quality checks

- No unverified claims of compliance or certification.
- No secrets, keys, tokens or customer identifiers in the report.
- Every positive result and negative result has a clear statement of what it
  proves and what remains untested.
- A reviewer who did not execute the tests can follow the evidence from plan
  to finding to retest.
