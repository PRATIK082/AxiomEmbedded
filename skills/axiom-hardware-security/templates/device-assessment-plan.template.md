# Device Assessment Plan: <board or product name>

Authorized by: <name, role, approval reference and date>
Rules of engagement: <document reference, permitted actions, prohibited actions, stop contact>
Rework authorization: <not requested, or reference and approved rework scope>

## Scope and Authorization

- Owner: <accountable organization or team>
- Targets: <board name, revision, SoC, HSM or secure element, serials>
- Firmware baselines: <versions and hashes>
- Authorized dates and window: <start and end>
- Explicit exclusions: authorized bench devices only; field, third-party and
  public infrastructure targets are excluded.
- Destructive scope: <not authorized, or approval reference, spare board and
  data handling plan>
- RF and shield rules: <enclosure, permitted bands and monitoring>

## Objective and Success Criteria

<Release gate, supplier assurance or design-review question. Link candidate
tests to threats and HSM readiness items.>

## Device Inventory and Attack Surface

| Asset | Interface or surface | Protection claim | Test category | Baseline hash |
|---|---|---|---|---|
| <SoC or board> | <UART, JTAG, SPI> | <debug lock, readout protection> | <category> | <hash> |

## Methodology

1. Non-invasive baseline, board documentation and firmware hashes.
2. Debug interface and lifecycle review.
3. Memory and firmware protection review.
4. HSM and secure element readiness review.
5. Bounded side-channel and fault-injection evaluation.
6. RFID/NFC/wireless and OTA update review in required isolation.
7. Anti-tamper and detection validation.
8. Reporting, cleanup and retest.

## Safety and Legal Boundaries

- ESD-safe bench, current-limited supply, voltage monitor and emergency stop.
- Rework only with written authorization and a spare target.
- RF only inside a shielded enclosure with an interlock.
- Glitch fixture limits defined with abort conditions and a safety approver.
- No extracted secrets, keys or personal data in the shared workspace.
- References use NIST SP 800-115 and ISO/SAE 21434 as clause maps only.

## Findings

Record planned finding IDs and observations here as tests execute. Use
severity levels critical, high, medium, low or informational.

## HSM and Secure Element Assessment

<State whether HSM, secure element, SHE, TPM, TEE or secure boot scope applies
and link the HSM readiness review template. Identify key ownership, firmware
revision and future HSM skill links.>

## Roles and Reviewer Gate

- Builder: <name>
- Safety approver: <name>
- Independent reviewer: <name>
- Review date: <date>

## Deliverables

- Device assessment plan
- Test matrix
- Finding records
- HSM and secure element readiness review when in scope
- Security assessment report and run manifest

## Acceptance Criteria

- Authorization, rules of engagement, rework authorization and safety plan are
  complete.
- Matrix checker passes with every required category covered.
- Baseline evidence, detection mapping and reviewer sign-off are recorded.
- Cleanup, secret redaction and board restoration are checked.
