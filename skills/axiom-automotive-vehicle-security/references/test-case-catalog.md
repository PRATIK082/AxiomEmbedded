# Test Case Catalog (Vehicle Security)

These are seed cases to adapt into the project test matrix. Each seed has a
positive control case and a negative or abuse case. Replace identifiers,
protocols and expected results with project-specific values; never copy
customer data or secrets into the matrix.

## A. CAN and CAN FD

- VSS-A1 positive: passive capture of periodic traffic; baseline identifiers,
  cycle times, bus load and error counters are recorded and hashed.
- VSS-A2 negative: replay an altered payload or unauthorized identifier;
  gateway filtering, bus health and detection rules are evaluated.
- VSS-A3 negative: bounded fuzzing on an isolated bench with a stop rule;
  observe unintended state changes, error frames and recovery.

## B. Diagnostics

- VSS-B1 positive: enumerate documented UDS services, sessions and read-only
  identifiers; confirm session timeout and negative response codes.
- VSS-B2 negative: attempt unauthorized security access and repeated failed
  attempts; confirm lockout, timing and logging.
- VSS-B3 positive: verify OBD-II mode reads and emissions-related data behave
  as specified on the bench.
- VSS-B4 negative: send KWP2000 or UDS requests from an unauthorized tester
  context; confirm gateway or ECU denial.

## C. Firmware and boot

- VSS-C1 positive: boot a valid signed image and confirm version, counters and
  measured values.
- VSS-C2 negative: corrupt an image and present an older signed image; confirm
  rejection, rollback block, recovery and event logging.
- VSS-C3 negative: attempt debug unlock in provisioned state; confirm denial,
  authorization requirements and audit event.
- VSS-C4 positive: verify recovery from interrupted update on the bench with a
  known-good image.

## D. IVI and telematics

- VSS-D1 positive: inventory services on the lab VLAN and confirm expected
  authentication boundaries.
- VSS-D2 negative: attempt unauthenticated access to a privileged local
  service and inspect credential storage handling.

## E. RF entry

- VSS-E1 positive: normal lock/unlock capture inside a shield; check counters.
- VSS-E2 negative: replay a capture and simulate a relay; confirm counter,
  timing or distance checks and alerting.

## F. GNSS

- VSS-F1 positive: receiver locks to the simulator with plausible fix and time.
- VSS-F2 negative: inject a position and time jump inside the shield; confirm
  plausibility checks and safe-state behavior.

## G. EV charging

- VSS-G1 positive: complete a simulated ISO 15118 session with valid
  certificates and normal V2G state sequence.
- VSS-G2 negative: invalid certificate and out-of-order V2G message; confirm
  session termination, safe state and logging.

## H. HSM and secure boot

- VSS-H1 positive: verify lifecycle state, debug lock, secure boot and
  measurement reporting against the provisioning record.
- VSS-H2 negative: attempt unauthorized debug unlock and unsupported
  zeroization path on a bench fixture; confirm denial and tamper telemetry.

## I. Detection validation

- VSS-I1 positive: baseline traffic produces no false alerts and all asset
  heartbeats are present.
- VSS-I2 negative: replay the documented negative behaviors and measure rule
  hit, delay, fields and triage quality.
