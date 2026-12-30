# Attack Surface and Interfaces

This skill is original AxiomEmbedded content. Use this catalog to inventory a
board or embedded product and map each surface to a test category and a
protection claim.

## Debug and Test Interfaces

- UART, USB-serial console, secondary console headers and service ports.
- SWD, JTAG, cJTAG, boundary scan and trace ports.
- Boot strap pins, recovery buttons, mode pins and test pads.
- Diagnostic firmware modes, factory menus and engineering commands.
- On-chip debug authentication, lifecycle states and lock bits.

Protection claims to verify: disabled or authenticated access in provisioned
state, lifecycle gate, no default credentials, audit trail, recoverable lock
and no bypass through alternative pins or boot modes.

## Memory and Storage Interfaces

- SPI NOR/NAND flash, I2C EEPROM, eMMC, SD, OSPI and external RAM.
- Chip-off, socketed flash and in-circuit probing exposure.
- Readout protection, sector locks, encrypted storage and integrity checks.
- OTP fuses, configuration words and key slots.

Protection claims to verify: readout and write protection, confidentiality of
provisioned data, integrity verification at boot, unambiguous lock policy and
safe error handling.

## Firmware and Boot Chain

- ROM, first-stage bootloader, secure boot verifier, recovery boot and update
  client.
- Signed image format, key selection, anti-rollback counters and debug policy.
- Marketing or debug firmware variants and fallback images.

Protection claims to verify: cryptographic verification of the full chain,
failure policy on bad signatures or versions, protected counters, recovery
without weakening verification and no residual development backdoors.

## HSM, Secure Element and TEE

- Discrete secure element or HSM, integrated security subsystem, TPM, TEE and
  protected key storage.
- Secure boot, measured boot, attestation, RNG, monotonic counters and tamper
  interfaces.
- Provisioning interfaces, key ceremony ports and debug authentication.

Detailed assessment guidance lives in `references/hsm-and-secure-element.md`.

## Side-Channel and Fault Injection

- Power rails, decoupling, core supply and clock generation.
- EM radiated or coupled traces during secret-dependent operations.
- Voltage, clock and reset glitch sensitivity.
- Security checks in boot lock, debug authentication, signature verification
  and key handling.

Protection claims to verify: constant-time or masked implementations where
claimed, glitch detectors, fault flags, safe reset and no single-fault bypass.

## RFID, NFC and Wireless

- Contactless credentials, pairing modes, BLE/Thread/Zigbee radios and
  proprietary RF links.
- Test modes, default pairing secrets and replay windows.
- Antenna and enclosure shielding boundaries.

Protection claims to verify: mutual authentication, replay resistance, fresh
session keys, rate limiting, secure pairing and no test mode in production.

## Update and Recovery

- Cable, ECU, OTA, USB and debug-port update paths.
- Manifest signing, transport security, rollback prevention, power-loss
  recovery and backup images.
- Version downgrade and key revocation policy.

Protection claims to verify: signed manifest verification before install,
anti-rollback enforcement, atomic recovery and logging of rejected updates.

## Supply Chain and Provisioning

- Incoming inspection, test keys versus production keys, provisioning station
  separation, serial and key registers, RMA returns and decommissioning.

Protection claims to verify: unique production credentials, no shared test
keys, zeroization before RMA and auditable provisioning.

## Detection and Anti-Tamper Surfaces

- Tamper switches, case sensors, voltage and clock monitors, watchdog and reset
  cause registers.
- Boot failure counters, debug unlock counters, signature failure logs and
  secure event journals.
- Telemetry export paths and log integrity protections.

Protection claims to verify: tamper events survive reboot, logs are integrity
protected, alerts within an agreed latency and no false positives in normal
operation.
