---
name: axiom-cloud-device-management
title: Cloud Device Management
description: >
  Designs vendor-neutral device-cloud services for connected products:
  provisioning and credential lifecycle, telemetry streaming with buffering
  and dedupe, desired/reported state reconciliation, layered settings,
  request/response RPC, and remote logging. Use when building or reviewing a
  device management backend, an IoT fleet service, or the firmware side of
  a device-cloud contract. Near-miss triggers: "devices show offline",
  "settings do not stick", "telemetry gaps", "how does the device get its
  certificate", "the command never arrived".
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [platform]
platforms: [mcu, mpu, soc]
axiom:
  activity: architecture
  dotted_name: axiom.platform.cloud_device_management
  domain: platform
  subdomain: platform
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: []
  checklists: [checklists/review.yaml]
  templates: [templates/device-cloud-contract.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [requirements, architecture, design, implementation, verify]
  standards: []
  artifact_types: [service contract, device twin schema, telemetry schema, provisioning flow, RPC catalog, logging policy]
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [device classes, connectivity profile, data classes and rates, tenancy model, security boundary, offline behavior]
  outputs: [device-cloud contract, provisioning design, state and settings schema, telemetry pipeline spec, RPC catalog, remote logging policy]
  required_tools: []
  optional_tools: []
---
# Cloud Device Management

## Purpose

Define the contract between a fleet of devices and the cloud services that manage them, in a way that survives bad networks, clock skew, duplicated messages, reconnects, and multi-tenant deployment.

The skill covers six services every device-cloud system needs: provisioning and credentials, telemetry streaming, desired/reported state, settings, RPC, and remote logging. It is vendor-neutral: the same contract applies whether the backend is a managed IoT platform, a self-hosted broker, or a set of HTTP services.

Out of scope: application-specific analytics on the collected data, the internal implementation of the cloud vendor, and regulatory privacy review (the design consumes its constraints).

## When to Use

- Building a device management backend or the firmware client for one.
- Reviewing an existing IoT service for reliability, security, or data loss.
- A field issue points at state, settings, commands, or logs not reaching devices or not being reflected back.
- Defining a multi-tenant product where devices belong to customers.
- Near-miss triggers: "devices show offline", "settings do not stick", "telemetry gaps", "how does the device get its certificate", "the command never arrived", "we do not know what version is deployed".

## When Not to Use

- A single device on the lab network with no fleet or tenancy concerns.
- Pure cloud application work with no device side.
- As a substitute for a security architecture review of the whole product; this contract feeds that review, it does not replace it.

## Required Inputs

- Device classes and hardware revisions, with connectivity profile: always-on, duty-cycled, cellular, lossy, behind NAT.
- Data classes and rates: telemetry, events, logs, commands, bulk transfer, with size and frequency.
- Tenancy model: who owns devices, how they are grouped, whether one device can move between tenants.
- Security boundary: what runs on the device, what the cloud trusts, where keys live, what must never leave the device.
- Offline behavior expectations per service: buffer, drop, queue, or fail.
- Deployment targets: cloud regions, data residency, retention policy.

## Optional Inputs

- Existing device protocol and message schemas.
- Fleet size projections and growth rate.
- Cost budget for bandwidth, storage, and cloud operations.
- Support tooling requirements: how an operator inspects a device.
- Prior incident reports.

## Prerequisites

- Device hardware has a unique identity and a place to store a secret (secure element, TPM, OTP, or at minimum protected flash).
- A certificate authority or token issuer exists, or can be created.
- A time source available on the device, or a provisioning design that works without it.
- A message broker or HTTP endpoints with authentication.
- A schema registry or a versioned schema in the repository.

## Execution Workflow

1. Normalize the request: device classes, services in scope, data classes, tenancy, security boundary.
2. Write the service contract table: service, direction, transport, delivery guarantee, ordering, offline behavior, size limit.
3. Design identity and provisioning end to end, from factory secret to operational credential, including rotation and revocation.
4. Define telemetry schemas, sequence and time semantics, buffering, and dedupe.
5. Define the desired/reported state document, its versioning, and the reconciliation rules.
6. Define the settings model: layers, typed schema, validation, rollout, and drift detection.
7. Define the RPC catalog: methods, direction, idempotency, timeout, offline policy, authorization, audit.
8. Define remote logging: levels, triggers, buffer, redaction, quotas, crash dump path.
9. Define contract versioning and capability negotiation.
10. Define observability per device: last seen, connection state, error counters, telemetry lag, state drift.
11. Threat-model the credentials and every server-side authorization point.
12. Write conformance tests for the device client and the service.
13. Review the full contract against the checklists.
14. Produce the deliverables and record open decisions with owners.

## Tool Invocations

No MCP tool is required; `axiom.mcp_tools` is empty. The procedure runs with
local tools and this skill's companion validator.

- Schema tooling validates every document and message against its versioned
  schema; the conformance tests run against device and service sides.
- `python scripts/validate.py` (no arguments): self-check of this skill
  package (required sections, companion files, ASCII).
- `python scripts/validate.py <artifact>`: section and marker check for one
  contract record; run it before human review.
- `checklists/review.yaml`: gate list for the reviewer; each gate needs a
  recorded result.

## Identity and Provisioning

- Device identity is immutable and hardware-rooted: a serial from a secure element, or the hash of a device public key. A MAC address alone is not identity; it is spoofable and can change.
- The tenant is derived from the authenticated credential on the server. Never trust a tenant or device id in the request body.
- Provisioning stages: factory injects a per-device secret into protected storage; first boot authenticates to a bootstrap endpoint; enrollment validates the device record, assigns the tenant when claimed, and issues an operational certificate or token; a user or operator claims the device with a claim code, QR payload, or pre-claim at manufacture; the device then connects operationally and receives its desired state.
- Zero-touch provisioning is the default goal: no human types a secret on the device.
- Clock: certificate validity needs time. If the device has no reliable clock at first boot, the bootstrap credential is long-lived and narrowly scoped, or the server tolerates a bounded clock skew. Document which.
- A device is re-provisioned or transferred between tenants only through an audited administrative flow that revokes the old credentials.

## Credential Lifecycle

- Prefer mutual TLS with per-device certificates for the long-lived identity, and short-lived bearer tokens for service calls.
- Credentials are scoped: a device credential authorizes device operations for that device and tenant only.
- Rotation issues the new credential while the old one still works, with an overlap window shorter than the remaining lifetime; the device proves the new one before discarding the old.
- Revocation is immediate server-side; the device discovers it on the next connection and enters a recovery flow.
- An offline device may hold an expired credential; the reconnect flow is explicit and does not require a factory reset by default.
- Secrets never appear in logs, telemetry, crash dumps, or support bundles.
- The server stores only what it needs: public keys and hashes, never device private keys.

## Telemetry Streaming

- Every telemetry message carries: device id, schema version, monotonic sequence, device timestamp with a clock-valid flag, and the payload.
- Ordering and dedupe: ingest is at-least-once. Consumers dedupe by (device id, sequence) or a message id. Exactly-once delivery is not claimed; exactly-once effect is achieved by idempotent consumers.
- Time: the device clock may be wrong. Ingest time is authoritative for arrival order; device time is authoritative for meaning. Keep both and the clock-valid flag.
- Buffering on the device: a bounded ring with an eviction policy per class. High-priority events evict old low-priority telemetry, never the reverse. Record and report dropped counts.
- Backpressure from the cloud: quotas and throttling are explicit, and the response tells the device how long to wait. The device does not spin-retry.
- Batching and compression have a maximum payload; a batch is either all-or-nothing or individually acknowledged, stated explicitly.
- Sampling policy is a product decision recorded in the schema, not a silent firmware behavior.
- Retention per data class; redaction happens before upload, not only in the cloud.
- Health signals: last seen, connection state, telemetry lag, error counters, buffered backlog.

## Desired and Reported State

```json
{
  "device_id": "dev-7f3a",
  "state_version": 42,
  "desired": {"sample_rate_hz": 10, "led": "green", "channel": "stable"},
  "reported": {"sample_rate_hz": 10, "led": "amber", "channel": "stable",
               "applied_version": 41, "last_error": null},
  "delta": {"led": "green"}
}
```

- `desired` is owned by the cloud; `reported` is owned by the device. The cloud never writes `reported`.
- The device applies the delta, then reports success or failure with a reason. A silently unapplied setting is a bug.
- Freshness is decided by `state_version`, not timestamps. The device rejects a stale desired document and reports why.
- The delta is computed from versions and values, so a reverted setting is reapplied.
- Patch semantics are chosen and documented: JSON merge patch or JSON Patch. Array behavior differs between them and surprises teams.
- Desired documents have a TTL or an owner; a forgotten experiment must not become permanent configuration.
- Reconciliation runs on connect, after reconnect, and periodically. A device offline for a week converges without replaying a week of intermediate states.
- The document has a size limit and a schema; unbounded state is a denial of service.

## Settings

- Layers, lowest to highest precedence: factory defaults, product, fleet, group, device override. The effective value and its source are reported back.
- Every setting has a type, unit, range or enum, a default, and a description.
- Validation runs on both sides. The device rejects an invalid value and reports why; the cloud refuses to publish one.
- Unknown keys: choose explicitly between reject and preserve. Never silently drop a key with meaning.
- Staged rollout of settings uses the same wave logic as firmware: canary groups, halt criteria, revert to the previous value.
- Sensitive settings are separated from general configuration, access controlled, and audited on every change.
- Drift detection compares the reported effective configuration with the desired one per key.
- A setting change that requires a reboot is marked as such; the device reports pending versus applied.

## RPC

- Catalog every method: name, direction (cloud to device or device to cloud), request and response schema, idempotency, timeout, offline policy, authorization, rate limit.
- Cloud-to-device commands carry an idempotency key. A duplicate returns the previous result instead of executing twice.
- Offline policy per method, chosen deliberately: fail fast, or queue with a TTL and a maximum depth. Never an unbounded queue.
- Long-running operations return an operation id; completion is polled or subscribed to.
- Timeouts are enforced on both ends; a late response is discarded by correlation id.
- Authorization is per method and per device, derived from the credential, and every invocation is audited with who, what, when, and result.
- Device-to-cloud calls are rate-limited and authenticated the same way.

## Remote Logging

- Log levels change remotely with a TTL and automatic revert, so a forgotten debug level does not last forever.
- The device keeps a bounded ring buffer; upload is triggered by a command, a crash, an error threshold, or a time window.
- Redaction applies before the buffer is written for sensitive fields, and again before upload as defense in depth.
- Per-device and per-fleet quotas prevent a noisy device from becoming a cost incident.
- Crash dumps carry a build id; the symbol pipeline resolves it to exact artifacts. A dump without symbols is not debuggable.
- Structured logs with fields beat free text; never parse log text in production logic.
- Logs inherit the retention and privacy policy of their data class.

## Contract Versioning

- Every service has a contract version and the device reports its capabilities at connect.
- The server supports a range of versions and declares deprecated ones with an end date.
- Additive changes are backward compatible; removing or changing a field is a new major version.
- Feature flags allow gradual rollout, but a flag never removed becomes permanent debt: give each one an owner and an expiry.

## Decision Rules

- Identity comes from the credential, never from the payload.
- At-least-once plus dedupe beats a promise of exactly-once.
- `reported` is device-owned; the cloud never fabricates it.
- Version decides state freshness; timestamps are advisory.
- Offline is a normal state, not an error; each service defines its behavior.
- Queue a command only when its offline policy is explicit.
- Unknown fields are either rejected or preserved, never silently dropped.
- Every setting has a default, a range, and a validation message.
- Logs are data with retention and redaction, not a debugging afterthought.
- If the device cannot recover its credential without a factory reset, the recovery flow is incomplete.

## Checklists

Identity and provisioning: hardware-rooted immutable id; factory secret in protected storage; bootstrap credential scoped and time-tolerant; claim and tenant assignment audited; rotation, revocation, and recovery defined.

Telemetry: schema versioned with sequence and time semantics; dedupe key defined; buffer bound and eviction policy per class; dropped counts reported; retention and redaction stated.

State: desired and reported ownership clear; version-based concurrency; patch semantics documented; TTL or owner for desired; reconciliation on connect and periodic.

Settings: layers and precedence defined; type, range, default, unit per setting; validation on both sides; effective value and source reported; sensitive settings audited.

RPC: catalog complete; idempotency, timeout, offline policy per method; authorization and audit.

Logging: TTL on remote levels; ring buffer bound and triggers; redaction before buffer and upload; quotas; build id to symbols pipeline.

## Deliverables

- `device-cloud-contract.md`: service table, delivery guarantees, limits.
- `provisioning.md`: factory to operational flow, rotation, revocation.
- `state-and-settings-schema.yaml`: desired/reported documents and settings.
- `telemetry-schema.md`: fields, units, sequence, time, retention.
- `rpc-catalog.yaml`: methods, policies, authorization.
- `logging-policy.md`: levels, triggers, redaction, quotas.
- `conformance-tests/` for device and service sides.

## Acceptance Criteria

- Every service states its delivery guarantee, ordering, offline behavior, and size limit.
- A device can be provisioned, rotated, revoked, and recovered without a factory reset in the normal case.
- Telemetry duplicates are harmless and gaps are detectable.
- Desired state converges after a long offline period and reports failures.
- Every RPC has an idempotency and offline policy.
- Logs and telemetry never contain secrets.
- Tenant isolation is enforced from the credential at every endpoint.

## Validation Procedure

1. Schema-validate every document and message.
2. Run the provisioning flow from a factory-fresh device in the lab.
3. Simulate offline for a week, then reconnect and check convergence.
4. Duplicate, reorder, and delay telemetry; verify consumers are unaffected.
5. Send stale desired versions and verify rejection with a reason.
6. Revoke a device and verify it loses access on reconnect.
7. Cross-tenant test: a credential from tenant A cannot read or write tenant B.
8. Crash the device and verify the dump resolves to symbols.
9. Review server authorization code paths against the RPC catalog.

## Common Failure Modes

- Trusting a device id from the request body: one device impersonates another. Derive identity from the credential.
- Exactly-once claimed but not implemented: duplicates corrupt aggregates. Dedupe in the consumer.
- Cloud writes `reported`: drift is hidden. Never do it.
- Timestamp-based state comparison: a skewed clock reverts a good setting. Use versions.
- Unbounded command queue: a week offline replays stale commands. TTL and depth limit.
- Settings validated only in the cloud: the device applies garbage or silently ignores it. Validate both sides.
- Remote debug level left on: cost and privacy incident. TTL and auto-revert.
- Logs containing tokens: credential leak. Redact before buffering.
- Certificate expiry with no overlap: a fleet-wide outage. Rotation window.
- No clock at boot: certificate validation fails and the device locks itself out of provisioning. Design for time skew.
- Unknown setting silently dropped: a feature appears broken. Reject or preserve explicitly.

## Guardrails

- No secrets in telemetry, logs, crash dumps, or support bundles.
- No tenant or device identity accepted from client-supplied fields.
- No unbounded buffering on device or cloud.
- No remote command without authorization and audit.
- No debug feature without a TTL and an owner.
- Privacy constraints from the data classification are applied before upload.

## Three-zone autonomy

- **Core / evidence zone** (no AI access, a human is accountable): qualified artifacts, evidence records, safety-critical code. Changes need an approved human change request.
- **Gray zone** (AI assists, human decides): the AI plans and drafts; a human approves every step.
- **Non-critical zone** (AI acts freely): documentation, examples, generated scaffolding, low-risk refactors, still subject to review.

## Copyright-safe standards references

Only identifiers, clause numbers, and applicability metadata are stored; normative text is never reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | (none declared) | LOW |

## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety- or security-critical: human approval plus an impact assessment |
| HIGH | Significant impact: review required |
| MEDIUM | Moderate impact: standard review |
| LOW | Minor impact: routine review |

Rules default to MEDIUM unless marked CRITICAL or HIGH in the rule map.

## Deviation management

Every deviation is filed with rule ID, justification, location, approver, and date. A CRITICAL-rule deviation also needs safety-lead approval and an impact assessment. Deviations are tracked artifacts, not comments.

## References

- `references/overview.md`: scope, companion map, and standards policy.
- `references/service-contract.md`: required service fields and invariants.
- `scripts/validate.py`: package self-check and artifact validation.
- `checklists/review.yaml`: review gates.
- `templates/device-cloud-contract.template.md`: contract template for the
  six services.
- `tests/evals.json`: evaluation scenarios.
- Standards: none declared; identifiers and project-authored interpretations
  only, never normative text.
