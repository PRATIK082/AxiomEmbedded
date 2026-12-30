# Security Assessment Report: <program or ECU name>

Authorized by: <name, role, approval reference and date>
Rules of engagement: <document reference and constraints>

## Scope and Authorization

- Targets tested: <bench and ECU list>
- Firmware and tool versions: <versions and hashes>
- Assessment window: <dates>
- Bench-only statement: road and fleet testing excluded.
- Deviation register: <count and references, or none>

## Executive Summary

<Overall security posture, key risks, HSM readiness status and release
recommendation. Keep this section short and decision-oriented.>

## Methodology

<Phases executed, passive baseline, active tests, tools, safety isolation,
evidence handling and detection validation. Reference the test matrix.>

## Findings

| ID | Severity | Title | Affected asset | Evidence | Detection mapping | Status |
|---|---|---|---|---|---|---|
| AVS-F-001 | high | <title> | <asset> | <hash> | <rule ID> | open |

### Finding Detail Template

- Description and impact:
- Preconditions and safety level:
- Reproduction steps:
- Expected secure result versus observed result:
- Remediation guidance:
- Retest status:

## HSM and Secure Boot Readiness

<Summarize trust anchor, secure boot, key lifecycle, debug authentication,
secure diagnostics, SecOC, anti-rollback and zeroization evidence. Reference
the HSM readiness review. State limitations and avoid certification claims.>

## Detection and Defense Outcomes

<Detection rules exercised, true positives, false positives, blind spots and
recommended telemetry changes.>

## Safety and Legal Boundaries

- All testing stayed within the authorized bench, isolated or shielded scope.
- Stop conditions and incidents: <none or record>
- Secrets were redacted; evidence hashes are recorded in the run manifest.
- Standards references are clause maps only: ISO/SAE 21434 and UNECE R155.

## Limitations and Open Items

<Bench coverage limits, unavailable hardware, untested variants, open
questions and follow-up owners.>

## Deliverables

- Security assessment report
- Finding records
- Test matrix with execution status
- HSM readiness review
- Run manifest

## Acceptance Criteria

- Every finding has severity, evidence, remediation and retest status.
- Detection mappings are recorded for executed cases.
- Reviewer and human accountable approval are recorded before release.

## Reviewer Sign-off

- Builder: <name and date>
- Independent reviewer: <name and date>
- Human accountable approver: <name and date>
