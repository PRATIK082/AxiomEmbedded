# Assessment Plan: <program or ECU name>

Authorized by: <name, role, approval reference and date>
Rules of engagement: <document reference, permitted actions, prohibited actions, stop contact>

## Scope and Authorization

- Owner: <accountable organization or team>
- Targets: <vehicle bench, ECU list, bus, RF, GNSS, charging and HSM fixtures>
- Firmware and configuration baseline: <versions and hashes>
- Authorized dates and window: <start and end>
- Explicit exclusions: bench-only engagement; road, fleet and unapproved RF work
  are excluded.
- Destructive work: <not authorized, or approval reference and spare target>
- Data handling and disclosure: <evidence store, redaction, retention>

## Objective and Success Criteria

<Release gate, supplier audit or design-review objective. Link threat items
from the TARA to test categories.>

## Inventory and Attack Surface

| Asset | Interface | Protocol or service | Baseline version | Test category |
|---|---|---|---|---|
| <ECU or subsystem> | <OBD-II, CAN, UDS> | <CAN FD, ISO-TP> | <hash> | <category> |

## Methodology

1. Baseline capture and inventory confirmation.
2. Passive bus and diagnostic observation.
3. Diagnostics, firmware and boot review.
4. IVI, telematics, RF, GNSS and charging tests in the required isolation.
5. HSM and secure boot readiness review.
6. Detection validation and false-positive measurement.
7. Reporting, cleanup and retest.

## Safety and Legal Boundaries

- Bench, isolated, shielded or HIL safety level per case.
- Power limits, recovery plan, emergency stop and stop conditions.
- RF only inside a shielded enclosure; no external radiation.
- High-voltage EV work only under the site safety plan.
- No real customer data, secrets or production keys in the evidence package.

## Findings

Record planned finding IDs and open observations here as tests execute. Use
severity levels critical, high, medium, low or informational.

## HSM and Secure Boot Readiness

<State whether HSM, SHE, EVITA, TPM, TEE or secure boot scope applies and link
the readiness review template. Reference ISO/SAE 21434 and UNECE R155 mapping.>

## Roles and Reviewer Gate

- Builder: <name>
- Safety approver: <name>
- Independent reviewer: <name>
- Review date: <date>

## Deliverables

- Assessment plan
- Test matrix
- Finding records
- HSM readiness review when in scope
- Security assessment report and run manifest

## Acceptance Criteria

- Authorization and scope are complete.
- Test matrix checker passes with positive and negative cases.
- Evidence, detection mapping and reviewer sign-off are recorded.
- Cleanup, redaction and recovery checks are complete.
