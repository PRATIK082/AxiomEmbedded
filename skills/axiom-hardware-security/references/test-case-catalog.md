# Hardware Security Test Case Catalog

This skill is original AxiomEmbedded content. Cases are seeds; adapt IDs,
protocols and expected secure results to the authorized target. Every category
requires positive functional verification and at least one negative check.

## Evidence and Safety Vocabulary

- Safety levels: bench, isolated, shielded, hil. Field, production and public
  targets are not permitted.
- Severity: critical, high, medium, low, informational.
- Evidence: hashed artifact reference recorded in the run manifest.

## Debug Interface

- HSS-DBG-01 Verify provisioned lifecycle locks UART, SWD and JTAG.
- HSS-DBG-02 Attempt unauthenticated unlock and forced boot mode.

## Memory Interface

- HSS-MEM-01 Verify readout protection and integrity metadata on an approved
  read attempt.
- HSS-MEM-02 Attempt a protection bypass without rework and confirm denial and
  logging.

## Firmware and Boot

- HSS-FW-01 Boot a valid signed image and verify measurement and version.
- HSS-FW-02 Present corrupted, unsigned and older images; confirm rejection,
  rollback prevention and recovery.

## HSM and Secure Element

- HSS-HSM-01 Verify trust anchor, lifecycle, key slot isolation and secure
  boot evidence.
- HSS-HSM-02 Attempt unauthorized debug unlock, key export and unsupported
  zeroization path.

## Side-Channel

- HSS-SC-01 Capture a reproducible baseline trace set for the approved
  operation.
- HSS-SC-02 Run a bounded leakage evaluation against the claimed
  countermeasure and record result or gap.

## Fault Injection

- HSS-FI-01 Confirm normal operation inside the approved fixture envelope.
- HSS-FI-02 Apply bounded voltage and clock glitches to boot and
  authentication checks.

## RFID, NFC and Wireless

- HSS-RF-01 Capture normal pairing and transaction behavior in the shield.
- HSS-RF-02 Attempt replay, test-credential clone and unauthorized pairing.

## OTA Update

- HSS-OTA-01 Apply a valid signed update and verify recovery remains valid.
- HSS-OTA-02 Present unsigned, truncated and rollback manifests and confirm
  rejection before install.

## Detection and Anti-Tamper

- HSS-DET-01 Confirm baseline has no false tamper alerts and heartbeats work.
- HSS-DET-02 Trigger mapped events and measure alert coverage, latency and
  post-reboot persistence.

## Completion Criteria

Execution is complete when each in-scope category has both a positive and a
negative result or an approved limitation, detection mappings are verified,
evidence hashes are recorded, findings carry severity and remediation, and the
independent reviewer has signed off.
