---
name: axiom-iot-connectivity-stack
title: IoT Connectivity Stack
description: >
  IoT Connectivity Stack workflow for generic-embedded. Use when iot
  connectivity stack tasks arise in generic-embedded projects.
version: 1.2.1
author: PRATIK082
license: Apache-2.0
domains: [generic-embedded]
platforms: [mcu]

axiom:
  dotted_name: axiom.generic-embedded.iot.connectivity.stack
  domain: generic-embedded
  maturity: experimental

  related_skills: []

  lifecycle: [discover, plan, implement, verify, evidence]
  standards: []
  artifact_types: [report, manifest]
  mcp_tools: []

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [repository path, objective, constraints]
  outputs: [run report, run manifest]
  required_tools: []
  optional_tools: []
---
# Axiom IoT Connectivity Stack

## Purpose
Own the device-side connectivity layer of a connected product: the client
lifecycle, the service set derived from the product archetype, the telemetry
contract, the update path, and the version discipline that keeps an SDK
compatible with its RTOS. Turn "connect the device" into a decided, testable,
evidenced design instead of a pile of sample code.

Scope: device connectivity, remote services, update-client architecture.
Out of scope: radio design, bootloader signing, key custody, backend work.

## When to Use
- A device must connect to a backend for telemetry, configuration, commands,
  logs, or updates.
- An existing connected product needs a version audit, a new service, a
  hardened update path, or a diagnosed reconnect problem.
- A platform decision is needed: which SDK/RTOS pair to use, or whether to use
  one at all.
- Bench measurements must become trustworthy claims before they are reported.

## When Not to Use
- As certification proof.
- To design RF matching, antennas, or PHY-level radio behavior (hardware
  skills own that).
- To own bootloader signing, key custody, or anti-rollback provisioning
  (bootloader and security skills own that).
- When the hardware identity or platform version cannot be read from the
  project: record the gap instead of guessing.

## Required Inputs
- Repository path and target files.
- Objective and constraints.
- The project's dependency manifest and lockfile(s).
- Hardware identity: board or SoC family, connectivity interface (cellular,
  Wi-Fi, Ethernet, BLE, 802.15.4, LoRa), and any external modem or shield.
- Backend endpoint policy and the credential provisioning method (never the
  secret itself).

## Optional Inputs
- Prior reports and manifests.
- Network captures, power measurements, heap and stack profiles.
- Existing partition layout and update slot scheme.
- Fleet data: device counts, version distribution, failure codes.

## Prerequisites
- Base skills loaded; `axiom doctor --skip-tests` green.
- Platform and RTOS versions read from the manifest, not remembered.
- A network interface demonstrated independently of the cloud client.
- Credentials reachable through the provisioning path, never pasted into
  source or into the conversation.

## Execution Workflow
1. Run the triage gate: project state, hardware, platform, manifest.
2. Record the compatibility pair (SDK x RTOS) and the upgrade stance.
3. Classify the product archetype and derive the service set.
4. Write the telemetry contract before any measurement.
5. Wire the client lifecycle in the required order.
6. Connect the update path and check its preconditions.
7. Validate structurally (scripts/ plus checklists/).
8. Record evidence; summarize assumptions, risks, and next actions.

## Triage Gate (before any code)

Ask these four questions in order and record every answer. Do not give API
advice before step 4 is complete.

| Step | Question | Recorded output |
|---|---|---|
| 1 Project state | Greenfield or brownfield? | Baseline: none, or the existing manifest plus lockfile |
| 2 Hardware | Which board, SoC family, and connectivity interface? | Hardware tier: verified, supported, unverified, or custom |
| 3 Platform | Which RTOS, and which IoT SDK or protocol stack family? | Platform pair and the update mechanism family it implies |
| 4 Manifest | Which versions are pinned today? | SDK version, RTOS version, and dependency owners |

Hardware tiers: verified (in the stack vendor's tested set), supported
(upstream board support, never CI-tested with this stack), unverified (boots
and networks, stack never run), custom (bring-up first; connectivity is a
separate milestone).

Rules:

- Brownfield work reads the manifest before the first sentence of advice.
- Greenfield work starts from a tagged reference release, and OTA exists from
  day one: a deployed device without an update path is a lifecycle liability.
- Never infer the platform from the chip name alone; the same silicon can run
  different RTOS families with different update mechanisms.

## Platform Fit

Be honest about fit. A trusted answer that states a constraint is worth more
than a forced path.

| Platform class | Fit | Path |
|---|---|---|
| RTOS with a first-party integration from the stack vendor | native | Use the vendor integration directly |
| RTOS supported through a maintained community port | experimental | Usable for prototypes; pin it, test it, and require a support plan before production |
| RTOS with a portable sockets and TLS layer but no SDK port | none at SDK level | Write a direct protocol client over the existing stack |
| Bare metal with a TCP/IP stack | none at SDK level | Direct protocol client with a minimal feature set |
| No network stack at all | none | Migrate to a supported platform, or add a qualified network stack first |

Escape-hatch hierarchy, each with its real cost:

| Tier | Path | Cost | Production caveat |
|---|---|---|---|
| 1 | Direct protocol client (for example CoAP/DTLS or MQTT/TLS) against the stable device API | Medium: you own encoding, retry, and security setup | Viable long-term only if you own the protocol conformance tests |
| 2 | HTTP/TLS gateway | Low to prototype | No server push: settings and update manifests are polled; higher power and data use; not a production default |
| 3 | Thin abstraction over a vendor library | High | You own the compatibility risk at every upgrade |
| 4 | Migrate to a supported platform | Project cost now, lower lifetime cost | Legitimate and often correct; say so plainly when it is true |

Negative capability statements build trust: "This skill does not make an
unsupported platform supported - it makes the gap explicit and priced."

## Version Discipline

### The two-axis pair

The pair is (IoT SDK version, RTOS version). Read both from the project
manifest. Never from memory, never from the last project. Write the pair at
the top of the report.

| SDK version | RTOS version | Status | Evidence |
|---|---|---|---|
| Pinned tag | Pinned tag | Supported / untested / incompatible | Build, link, connect, and one service round-trip on the target |

Rules:

1. Read the manifest before the first API sentence.
2. Upgrade both axes in tandem. Moving one alone produces a pair nobody
   tested; if the vendor's compatibility notes allow a split, cite them.
3. Call a pair "supported" only after build, link, connect, and one service
   round-trip on the target. Anything less is "untested".
4. Keep the pair in a compatibility record inside the project, not only in a
   chat transcript.

### Dependency ownership

For every dependency record who owns it:

| Dependency | Owner | Pinned version | Import source | May the project bump it? |
|---|---|---|---|---|
| Example: network stack | RTOS | Tag | RTOS manifest | Only through an RTOS upgrade |
| Example: IoT SDK | SDK vendor | Tag | SDK manifest | Only through an SDK upgrade |
| Example: codec library | Project | Tag | Project manifest | Yes, with a test run |

Rule: a dependency is changed only by its owner. Imported manifests are
upgraded by moving the parent tag, never by editing inside the import.

### Pinning rules

- Production manifests use tagged releases only. Branches and commit hashes
  are experiment-scoped, with an owner and an expiry recorded.
- The lockfile is committed; two clean builds must resolve to the same set.
- A pin without a readable version in the report is a finding, not a detail.

### Version-aware API notes

Before writing code for any service, check the release notes for the recorded
pair. Change classes to look for:

| Change class | What it looks like | What to re-check |
|---|---|---|
| Callback signature | Parameter list or return type changed | Every registered handler |
| Rename | Same behavior, new symbol | Call sites and internal docs |
| Blocking to async | Return value no longer means "done" | Error handling and buffer lifetime |
| Credential path | Hardcoded configuration removed | Provisioning path and first-boot setup |
| Log routing | Logs go through a pipeline or filter | Backend rule for device logs |
| Transport default | Polling vs server push changed | Power budget and latency claims |

### Breaking-change log

Keep one log per product, appended on every upgrade:

| Version | Date | Changed | Migration action | Test re-run |
|---|---|---|---|---|
| X.Y.Z | YYYY-MM-DD | Short name of the change | What the code must do differently | Which test proves it |

## Service Composition by Archetype

Pick the archetype closest to the use case, derive the service set, then
subtract only with a recorded reason. Do not enumerate APIs first and invent a
use case afterwards.

| Archetype | Service set | Typical trigger |
|---|---|---|
| Telemetry node | Streaming telemetry, remote settings, OTA, remote logging | A sensor or meter that reports and must be updated |
| Remotely configured sensor | Telemetry, desired/reported state, remote settings, RPC, OTA, remote logging | Configuration and commands matter: thresholds, calibration, on-demand reads |
| Fleet-managed product | All of the above plus per-unit identity and credential rotation | Many units with ownership, revocation, and audit needs |

Service glossary:

- Streaming telemetry: append-only time-series samples against a schema.
- Desired/reported state: device twin; the backend writes desired, the device
  writes reported, and convergence is observable.
- Remote settings: key-value configuration with a version; applied settings
  are acknowledged, not silently accepted.
- RPC: request/response command from backend to device, with an id and a
  result the backend can correlate.
- OTA: update manifest subscription, image download, flash handoff, boot
  validation, confirmation or rollback.
- Remote logging: device logs forwarded with levels and a drop policy.
- Identity: per-device credentials, rotation, and revocation.

Composition rules:

- "No OTA" needs an explicit exception with an owner and an expiry.
- Each service has an owner, a schema version, and a failure mode.
- Where the product ships in regulated markets, record the applicable
  regulation by identifier only (for example the EU Cyber Resilience Act)
  and let the compliance skill own the interpretation.

## Client Lifecycle (order is the contract)

1. Create the client.
2. Register callbacks: settings, RPC, and OTA manifest.
3. Wait for connection.
4. Start application work: telemetry, state reads and writes.

Registration before connect is intended behavior, not a race: callbacks fire
after the first sync, so a settings value pushed in that window is applied
once, not lost.

### Callback thread contract

- Callbacks run on the client thread, not the application thread.
- A shared scalar is atomic; a shared struct is mutex-protected. A bare global
  written in a callback and read elsewhere is a data race that stays silent
  until it does not.
- Keep callbacks short: copy the payload, signal a worker, return.
- Never block the client thread on I/O you own.

### Deferred disruptive actions

- Reboot, factory reset, credential change, and any action that severs the link
  are validated first, answered second, performed third.
- Pattern: callback validates, schedules a delayed work item, returns success;
  the work item acts after the response window.
- Test it: the backend must observe the response for a reboot command.

## OTA Architecture

### The update chain

1. Release check: compare the running version against the release channel's
   manifest.
2. Version compare: strict semantic ordering. Equal is not newer; build
   metadata is ignored; a prerelease sorts below its release; never compare
   version strings lexicographically.
3. Binary download: resumable transfer, per-chunk checks, full-image hash.
4. Flash handoff: the bootloader or update manager owns the write.
5. Next-boot validation: the new image proves itself (self-test,
   connectivity, watchdog, application heartbeat) before confirmation.
6. Rollback: failed validation restores the prior confirmed image and
   reports a reason code; silent fallback is forbidden.

### Preconditions

- Partition-scheme check: two image slots (or swap plus scratch), a settings
  partition, and reserved bootloader space. Verify against the board's flash
  map before designing the client, not after.
- TLS heap guard: measure the handshake peak with the real certificate chain,
  reserve headroom, and fail closed with a diagnosable error instead of
  running out of memory mid-download.
- No hardcoded token: credentials come from provisioning. A token in source,
  history, or a committed config is a HIGH finding: rotate and remove.

### Integrity is not authorship

SHA-256 proves the bytes are the bytes the sender intended; anyone can compute
it. Authorship is proven by a signature the bootloader verifies against a
provisioned public key. Never report "hash verified" as "authentic". Signing
policy, key custody, and anti-rollback belong to the bootloader and security
skills.

## Telemetry Contract (before measuring)

Record the contract before the first measurement:

- Endpoints and direction (uplink, downlink).
- Topology (device to gateway to broker to backend, or direct).
- Payload schema and maximum size.
- Cadence (periodic, event, on-change) and expected jitter.
- Channel and transport, with QoS and retry semantics.
- Power-save mode (always-on, tickless, deep sleep, modem power-save cycles)
  and its wake budget.
- Security posture: transport security, credential type, rotation plan.

Measurement honesty:

| Claim | Provable only if | Otherwise report |
|---|---|---|
| Delivery | Peer acknowledgement or a backend sequence audit | "Sent, not confirmed" |
| Loss rate | Known send count and known receive count at one point in time | "Unprovable" plus the missing evidence |
| One-way latency | Synchronized clocks or a single-observer timestamp | "Round-trip only" |
| Power | Measured rail, named instrument, sample window | "Estimate" |

- A send callback is not a receipt: it means "handed to the stack", not "arrived".
- Networking never owns an actuator output. The network path must not drive a
  safety-relevant output directly; the application owns authority and fails
  safe when the link is lost.

## Bench Control Authority

- Commands carry an identity, an issue time, and an expiry.
- Expired, stale, or replayed commands never renew authority.
- A STOP and a fresh re-arm are separate from reconnecting a dashboard. After
  STOP, authority requires an explicit re-arm, not a reconnect.
- A dashboard toggle is a request, not an authority grant.
- Log every bench command with timestamp and source; the log is evidence.

## Connection Edge Cases

- Reconnect storms: exponential backoff with jitter, a bounded retry budget,
  and a reported retry count.
- Credential rotation: overlap old and new, verify the new one, then revoke.
- Settings skew: the device reports the applied settings version; a mismatch
  is visible, never silently accepted.
- Time: certificates and replay protection need a clock; define the time
  source and the behavior before the first sync.
- Flapping link: distinguish "network down" from "backend rejecting"; the
  error class decides the retry policy.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.

## Decision Rules
- Flag every assumption; require human review for safety or security output.
- Prefer explicit configuration over invented defaults.
- A version pair, an archetype, and a telemetry contract are decisions with
  evidence, not boilerplate.
- When the platform does not fit, say so and price the alternatives.

## Workflow
Follow Execution Workflow; record per-step evidence in the run manifest.

## Deliverables
- Run report and manifest under `.axiom/runs/`.
- Compatibility pair record and dependency-owner table.
- Archetype-to-service map with owners.
- Telemetry contract and the measurement evidence behind each claim.
- Update path record: partition check, TLS heap guard, rollback test.

## Acceptance Criteria
- Checklist green; traceability complete.
- Manifest read; both versions recorded; no floating dependency in a
  production pin.
- Client lifecycle order proven by review or test.
- Update path validated including a failed-boot rollback.
- No measurement claim without its contract and evidence class.

## Acceptance
- Same gates, machine-checkable.

## Validation Procedure
- `validate_skills` plus checklist plus human gate.
- `scripts/validate.py` on the produced artifacts.
- Update path exercised on hardware or a faithful emulator, including one
  failed validation and one rollback.

## Common Failure Modes
- Missing inputs invented -> require explicit inputs.
- SDK and RTOS upgraded separately -> incompatible pair; upgrade in tandem.
- Advising from memory of an API -> renamed or removed function; check the
  recorded version first.
- Hash pin in a production manifest -> unreproducible support; tag it.
- Send callback treated as delivery -> false success in the report.
- Reboot performed inside the RPC callback -> the response is lost and the
  device reboots mid-acknowledgement.
- TLS handshake fits in the lab but not in the field -> heap guard with
  headroom.
- Partition scheme checked after the client is designed -> rework; check
  first.
- Hardcoded token -> credential leak; rotate and remove.
- Telemetry measured without a contract -> unprovable numbers.
- Network path driving an actuator -> fail-safe violation.

## Guardrails
- No secrets in files; no unsafe shell; no unvalidated paths; no network
  calls.
- Never claim certification or compliance from heuristic checks.
- PSK is development-only; production identity uses certificates or a
  documented exception with an approver and an expiry.
- Do not present an experimental platform fit as production-ready.

## Copyright-safe standards references

No normative text from any standard is reproduced here. Only rule identifiers,
clause numbers, applicability metadata, and project-authored interpretations
are stored; verification is against the cited edition.

### Rule ID -> clause map

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| iec-62443-secure-deployment | IEC 62443-4-2 (secure deployment) | HIGH |
| etsi-en-303-645-baseline | ETSI EN 303 645 (IoT cyber baseline) | HIGH |
| mqtt-v5-protocol-compliance | MQTT v5.0 (OASIS) | MEDIUM |
| coap-rfc7252-compliance | CoAP (RFC 7252) | MEDIUM |
| security-tls-configuration | TLS 1.3 configuration | MEDIUM |
| ble-core-spec-compliance | Bluetooth Core Spec | MEDIUM |
| zigbee-cluster-compliance | Zigbee Cluster Library | MEDIUM |
| matter-spec-compliance | Matter (CSA) spec | MEDIUM |
| thread-spec-compliance | Thread (Thread Group) spec | MEDIUM |

## Impact tiers

| Impact tier | Meaning | Typical handling |
|---|---|---|
| CRITICAL | Safety/security-critical; release blocker; core/evidence zone | Human approval required; no autonomous AI action |
| HIGH | Major correctness or compliance impact | Reviewed change; evidence required |
| MEDIUM | Moderate impact | Standard review |
| LOW | Minor or advisory | Batched review acceptable |

### Rule impact assignments

| Rule ID | Impact tier |
|---|---|
| iec-62443-secure-deployment | HIGH |
| etsi-en-303-645-baseline | HIGH |
| mqtt-v5-protocol-compliance | MEDIUM |
| coap-rfc7252-compliance | MEDIUM |
| security-tls-configuration | MEDIUM |
| ble-core-spec-compliance | MEDIUM |
| zigbee-cluster-compliance | MEDIUM |
| matter-spec-compliance | MEDIUM |
| thread-spec-compliance | MEDIUM |

## Deviation management

Any deviation from a rule or standard in this skill must be recorded as a
first-class artifact (not a code comment) with all of the following:

- Rule ID
- Reason
- File / location
- Approver
- Date

Deviations against CRITICAL rules require a safety/security lead approval and
an impact assessment. Store deviation records under the project evidence or
change-control location and link them in the traceability matrix.

## Builder + reviewer pairing

This skill produces reviewable artifacts. Its outputs must be
independently checked by a human reviewer or the domain review skill
before acceptance; solo use requires an explicit waiver recorded in
the deviation log.

## Three-zone autonomy

Autonomy is zoned by risk; the V&V boundary is the automation boundary.

- Core / evidence zone (AI no access, human accountable): certified or
  qualified artifacts, evidence records, safety/security-critical code, and
  release baselines. AI must not read or write here without an explicit
  human-approved change request.
- Gray zone (AI assistant + HITL): AI plans and drafts; a human decides and
  approves each step. Architecture, requirements, tests with safety impact,
  and verification-affecting configuration live here.
- Non-critical zone (AI unrestricted): documentation, examples, scaffolding,
  low-risk refactors, and tooling glue.

This skill's outputs are treated as gray-zone by default; AI may draft but
a human approves. AI must never act autonomously in the core/evidence zone.

## References
- Standard identifiers + landing URLs only.
