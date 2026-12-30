# Detection Engineering for Vehicle Security Tests

Every executed test case should answer two questions: did the security control
hold, and did the defense stack observe the attempt? Detection mapping is a
required matrix field for this reason.

## Detection layers

- On-board IDS or intrusion detection system: CAN IDS, Ethernet IDS,
  diagnostic monitors and host-based agents on IVI or gateway.
- Gateway and ECU logging: authentication failures, session anomalies,
  signature failures, rollback attempts, tamper events and safe-state entries.
- Telemetry and SIEM: correlated events from vehicle, backend and fleet with
  asset identity and synchronized time.
- Process controls: alerts routed to an owner, triage playbooks and escalation
  paths exercised during the assessment.

## Mapping by category

### CAN bus

Compare identifier frequency, cycle timing, payload distribution, bus load and
error counters against the baseline. Injection of a known identifier at a
different cycle or payload should be detectable by plausibility and timing
rules. Record latency from injection to alert and false positives on normal
traffic.

### Diagnostics

Detect unexpected sessions, repeated negative responses, security access
attempts outside the service schedule, lockout events, writes to sensitive
identifiers and diagnostic traffic from unauthorized testers. Confirm that
successful and failed attempts are both logged.

### Firmware and boot

Detect boot signature failures, invalid rollback counter updates, debug unlock
attempts, recovery-mode loops and unexpected boot stage versions. Confirm that
the event survives a reboot where required and reaches telemetry.

### IVI and telematics

Baseline open ports, exposed services, process starts and network flows.
Detection should cover new listeners, privilege changes, unexpected outbound
flows, update client anomalies and credential access attempts.

### RF entry and GNSS

Inside the shield, record replay attempts, relay timing, jamming or signal
loss, received power anomalies, position jumps, time inconsistencies and
plausibility-rule triggers. Confirm downstream safe-state behavior.

### EV charging

Detect certificate validation failures, unexpected TLS peers, out-of-order
V2G messages, session parameter changes and unsafe transition requests.
Confirm the simulator and target logs agree on the failure reason.

### HSM and secure boot

Detect lifecycle changes, failed debug authentication, tamper signals, key
zeroization events, SecOC freshness failures and counter anomalies. Confirm
events are attributable to an asset and protected from tampering.

## Measuring detection quality

For each rule record the test case ID, expected rule, observed rule, time to
alert, event fields, baseline false-positive count and blind spots. A rule that
fires only on lab traffic with unusual fields is a weak control; propose a
more robust signal. Findings should include detection gaps as separate items
so remediation can address prevention and detection independently.

## Handoff to blue team

Deliver a detection summary with rule IDs, log sources, required fields,
thresholds, known limitations and suggested validation queries. Pair each
new or changed rule with a regression test in the detection test suite.
