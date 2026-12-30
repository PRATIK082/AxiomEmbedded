# Hardware Security Assessment Report: <board or product name>

Authorized by: <name, role, approval reference and date>
Rules of engagement: <document reference and constraints>
Rework authorization: <not requested, or reference and approved scope>

## Scope and Authorization

- Targets tested: <board, revision, SoC, HSM or secure element, serials>
- Firmware and tool versions: <versions and hashes>
- Assessment window: <dates>
- Bench-only statement: field and public infrastructure targets excluded.
- Destructive actions: <none, or approved reference and spare board>
- Deviation register: <count and references, or none>

## Executive Summary

<Overall hardware security posture, HSM readiness status, key risks and
release recommendation.>

## Methodology

<Phases executed: baseline, debug, memory and firmware, HSM, side-channel and
fault evaluation, RF/wireless, OTA, detection validation, cleanup. Reference
NIST SP 800-115 and ISO/SAE 21434 as method and traceability identifiers.>

## Findings

| ID | Severity | Title | Affected asset | Evidence | Detection mapping | Status |
|---|---|---|---|---|---|---|
| HWS-F-001 | high | <title> | <board or HSM> | <hash> | <rule ID> | open |

### Finding Detail Template

- Description and impact:
- Preconditions, authorization and safety level:
- Reproduction steps:
- Expected secure result versus observed result:
- Remediation guidance:
- Retest status:

## HSM and Secure Element Assessment

<Summarize trust anchor, secure boot, lifecycle, debug authentication, key
provisioning, isolation, zeroization, counters, attestation and update
evidence. Reference the HSM readiness review. State limitations and make no
certification claim.>

## Detection and Anti-Tamper Outcomes

<Rules exercised, true positives, false positives, log integrity, event
survivability and recommended telemetry changes.>

## Safety and Legal Boundaries

- All work stayed inside the authorized bench, isolated or shielded scope.
- Stop conditions and incidents: <none or record>
- Rework and destructive actions matched the authorization record.
- Secrets were redacted; evidence hashes are recorded in the run manifest.

## Limitations and Open Items

<Coverage limits, unsupported interfaces, untested variants, supplier evidence
requests and follow-up owners.>

## Deliverables

- Hardware security assessment report
- Finding records
- Test matrix with execution status
- HSM and secure element readiness review
- Run manifest

## Acceptance Criteria

- Every finding has severity, evidence, remediation and retest status.
- Detection mappings are recorded for executed cases.
- Independent reviewer and human accountable approval are recorded.

## Reviewer Sign-off

- Builder: <name and date>
- Independent reviewer: <name and date>
- Human accountable approver: <name and date>
