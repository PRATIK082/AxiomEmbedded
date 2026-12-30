# Attack Surface Catalog

Use this catalog to convert a vehicle or ECU inventory into test candidates.
Select categories based on observed interfaces and TARA relevance; every
selected category still needs positive and negative cases in the matrix.

## In-vehicle networks

- CAN and CAN FD: arbitration, identifier filtering, gateway routing, bus-off
  recovery, diagnostic transport segmentation, load and timing behavior.
- LIN, FlexRay and automotive Ethernet where present: schedule handling,
  gateway exposure and service discovery.
- Test questions: can unauthorized frames reach restricted segments, can
  safety-critical timing be disturbed, do gateways enforce allow-lists, and do
  anomaly detectors separate normal bursts from injected traffic?

## Diagnostics

- UDS over CAN or DoIP, KWP2000 legacy paths and OBD-II emissions services.
- Sessions, security access, authentication, read/write identifiers, routines,
  DTC control and negative response handling.
- Test questions: are undocumented services reachable, is security access
  rate-limited and bound to expiry, can production keys or test keys slip
  through, and are diagnostic actions auditable?

## ECU boot and firmware

- Boot mode pins, bootloader protocol, flash layout, OTP/fuse state, debug
  ports and recovery mode.
- Signed update verification, anti-rollback counters, version reporting and
  failure fallback.
- Test questions: does an unsigned or modified image boot, can rollback bypass
  the counter, is debug access locked in provisioned state, and is recovery
  fail-safe?

## Infotainment and telematics

- Android Automotive, QNX and Automotive Linux service exposure, local
  privilege boundaries, credential storage, network shares and update clients.
- Telematics links to backend, certificate pinning, remote command
  authentication and log export.
- Test questions: can an untrusted app or local interface reach privileged
  services, is backend traffic authenticated and replay-resistant, and are
  secrets stored outside protected storage?

## RF entry and immobilizer

- Remote keyless entry, passive keyless entry and start, rolling code,
  challenge-response and immobilizer pairing.
- Test questions inside a shielded enclosure: do captured frames remain
  unusable, does relay testing trigger distance or timing checks, and do
  jamming or signal loss produce an alert and safe state?

## GNSS and positioning

- Receiver lock, time sync, position plausibility, dead-reckoning blending and
  downstream dependencies.
- Test questions in a shielded enclosure with a simulator: does the system
  reject implausible jumps, inconsistent time, or spoofed trajectories, and
  does it degrade safely?

## EV charging

- ISO 15118, power-line communication, TLS certificate validation, Plug and
  Charge, V2G message sequencing and charging state machine.
- Test questions against an isolated charger simulator: is certificate
  validation enforced, are out-of-order messages rejected, and does failure
  result in a safe state with proper logging?

## HSM and secure boot

- HSM, SHE, EVITA, TPM, TEE and ROM trust anchors; secure boot, secure
  diagnostics, SecOC, debug lifecycle, provisioning, zeroization, attestation
  and update.
- Test questions: is the chain of trust complete, are keys isolated and
  non-exportable, is debug locked with authorization, are counters
  monotonic, and can tamper or failure states be recovered without weakening
  protection?

## Cloud, update and supply chain

- OTA manifests, update transport, signing keys, rollback policy, telemetry
  ingestion, supplier build provenance and component inventory.
- Test questions: can a crafted update or manifest skip verification, are
  signing keys separated from build systems, and can a compromised component
  be revoked?
