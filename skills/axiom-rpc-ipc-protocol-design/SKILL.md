---
name: axiom-rpc-ipc-protocol-design
title: RPC and IPC Protocol Design
description: >
  Designs and reviews inter-processor and inter-process communication:
  framed messages with explicit versioning, request/response/notify
  semantics, router topology and addressing, credit-based backpressure,
  timeout and retry budgets, a canonical error space, traffic sniffing and
  decoding for debug, and an MPU-to-MCU bridge contract covering shared
  memory rings, doorbells, memory barriers and reset domains. Use when
  defining a new message protocol, integrating two processors, or debugging
  an unreliable IPC link. Near-miss triggers: "messages get lost", "the MCU
  stops responding", "design the wire format", "why is the link slow".
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [platform]
platforms: [mcu, mpu, soc]
axiom:
  dotted_name: axiom.platform.rpc_ipc_protocol_design
  domain: platform
  subdomain: platform
  category: architecture
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: []
  checklists: [checklists/review.yaml]
  templates: [templates/protocol-spec.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [requirements, architecture, design, implementation, verify]
  standards: []
  artifact_types: [protocol specification, frame schema, error registry, bridge contract, conformance vectors, traffic capture]
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [peer inventory, transport capabilities, payload classes, latency and throughput targets, failure modes]
  outputs: [protocol specification, frame layout, error mapping, bridge contract, sniffing guide, conformance test vectors]
  required_tools: []
  optional_tools: []
---
# RPC and IPC Protocol Design

## Purpose

Produce a message protocol between two or more processors that is boring to operate: the wire format is self-describing, the semantics are explicit, the failure behavior is designed rather than discovered, and a capture can be decoded later with the same codec that produced it.

The skill covers the full path: requirements, framing, versioning, message semantics, routing, flow control, timeouts, errors, the shared-memory bridge between an MPU-class host and an MCU-class peer, and the debugging tooling around all of it.

Out of scope: application business logic, TLS configuration, and the scheduling policy of either operating system (they are inputs, not deliverables).

## When to Use

- Defining a new protocol between an MPU and an MCU, between cores, or between a host and an embedded service.
- Reviewing an existing protocol for loss, duplication, stalls, or unbounded memory growth, or integrating a vendor module that speaks a mailbox or shared-memory interface and needs a contract.
- A link works on the bench but fails under load, after reset, or after a power cycle.
- Near-miss triggers: "messages get lost", "the MCU stops responding", "design the wire format", "why is the link slow", "it only fails when both sides are busy".

## When Not to Use

- A standard protocol already fits (a mature RPC framework, or a bus with an established transport layer) and no custom bridge is needed.
- The only question is a one-off byte sequence on a bench; use a bus analyzer directly.
- As a substitute for a security review of the endpoints. Authentication and authorization are separate workstreams this contract consumes.

## Required Inputs

- Peer inventory: who talks to whom, roles (initiator, responder, router), and which side owns lifecycle and reset.
- Transport capabilities: shared memory, mailbox, SPI, UART, socket, or a combination; maximum transfer unit; whether the transport guarantees order, delivery, or neither.
- Payload classes with maximum sizes and expected rates: control, events, telemetry, bulk transfer, log.
- Latency and throughput targets with the measurement point stated.
- Failure modes to survive: peer reset, lost interrupt, power loss, corrupted frame, overload, partial write.
- Security boundary: which peers are trusted, whether messages cross a privilege boundary, where secrets must never appear.

## Optional Inputs

- Existing protocol version and capture history.
- CPU load, flash, and RAM budgets for each side.
- Vendor errno tables and existing error codes to map.
- Reset and boot sequencing documents.

## Prerequisites

- Both sides build and flash from the same source revision.
- A capture point exists or can be added: logic analyzer on the physical link, or a loopback tap in the router.
- Agreement on endianness and fixed-width types, and a test harness that can inject drop, duplicate, reorder, delay, and corruption.
- Memory barriers and cache maintenance understood for both architectures before touching shared memory.

## Execution Workflow

1. Normalize the request: peers, payload classes, rates, latency budget, failure modes, security boundary.
2. Write the requirement table: message class, direction, max size, rate, latency, delivery guarantee, ordering guarantee.
3. Choose the transport per path and record its guarantees. Where it falls short, decide whether the protocol or the application compensates.
4. Define the frame layout: fixed header, version fields, opcode space, length, sequence, correlation, checksum, byte order, maximum size.
5. Define version negotiation and the compatibility rules for the next five years of the protocol.
6. Define semantics per message type: request, response, notify, stream; which are idempotent; which are retryable; what ordering is promised.
7. Define addressing and routing: endpoint identity, route table, loop prevention, discovery trust.
8. Define flow control and queue policy per message class.
9. Define every timer with a default, an owner, and an expiry action.
10. Define the canonical error space and the mapping tables at each boundary.
11. Write the MPU-to-MCU bridge contract: shared memory layout, ring discipline, barriers, cache ownership, doorbell recovery, heartbeat, reset states, version handshake, crash dump.
12. Define the sniffing and debugging plan: tap points, capture format, metrics, replay.
13. Produce conformance vectors: valid, boundary, malformed, and version-mismatched frames.
14. Review against the checklists; run the fault-injection matrix; record measured latency and throughput against the budget.

## Tool Invocations

No MCP tool is required: the specification, error registry, and conformance vectors are written and checked locally.

- Validate a protocol specification with `python scripts/validate.py <spec.md>`; with no argument the bundled template is checked.
- Use `references/frame-and-error-reference.md` for field constraints and the error space, and `checklists/review.yaml` as the design gate.
- Generate conformance vectors from the production codec, never from a second parser.
- A future MCP binding may capture and decode traffic read-only; it must not mutate the error registry or the bridge layout.

## Frame Format and Versioning

Fixed header, then an optional TLV payload. One endianness on the wire, stated once, usually little-endian.

| Field | Size | Purpose |
|---|---|---|
| magic | 2 B | Constant. Catches endianness and mis-framing early. |
| version_major | 1 B | Incompatible changes only. |
| version_minor | 1 B | Backward-compatible additions. |
| flags | 1 B | Message type bits; other bits zero on send, ignored on receive. |
| header_len | 1 B | Allows header growth. |
| opcode | 2 B | Method or event identifier. |
| sequence | 4 B | Per-sender monotonic counter. |
| correlation | 4 B | Echoed from request to response. |
| payload_len | 2 B | Payload bytes only, header excluded. |
| header_crc | 2 B | Optional where the transport is reliable. |
| payload | N B | TLV or a schema-defined body. |
| payload_crc | 4 B | Over the payload. |

- The major version changes only for incompatible changes and the minor for additions an old peer can ignore; at connect each side advertises its min/max and both use the highest common major and the lower minor.
- Within a major: never remove a field, never change a field's meaning, never reuse an opcode, and only append optional TLVs.
- Deprecation marks an opcode or field; removal waits for the next major. An unknown opcode is an error reply for a request and a counted drop for a notification - never a crash, never a guess.
- Every frame carries the version so a capture is self-describing; reserved bits are zero on send and ignored on receive, so future peers can use them without a version bump.
- The length field is validated before allocation: reject zero-length headers, lengths beyond the maximum, and lengths exceeding the received bytes.

## Message Semantics

| Type | Response expected | Delivery | Retry |
|---|---|---|---|
| Request | Exactly one response | At-most-once by default; at-least-once only with an idempotency key | Only with dedupe |
| Response | None | One per correlation id | Never retried |
| Notify | None | At-most-once | Not retried; may be dropped under pressure |
| Stream chunk | Final acknowledgement | Ordered under one correlation id, windowed | Whole stream or nothing |

- Idempotency: the key is (initiator identity, idempotency key). The server keeps a bounded dedupe table with a TTL and replays the stored response instead of executing twice.
- Duplicate detection: a repeated correlation id for a completed request returns the stored response, not a second execution.
- Ordering is FIFO per link and priority class, with no global ordering - state this so applications do not assume it. A response echoes the request's correlation id and carries either a result or an error, never both.
- A notify that must be reliable becomes a request with an acknowledgement, or a stream with a final ack. Do not silently upgrade delivery semantics.

## Router Topology

- Address: domain (2 B), service (2 B), instance (2 B); the opcode selects the method. Endpoints register an address, and routers forward by address without parsing the payload.
- The route table is versioned with a generation counter and reloads without dropping in-flight messages; an unknown destination returns an error to the source where possible, never a silent drop.
- Hop limit (TTL, starting at 8) is decremented per router; at zero the message is discarded and counted. Loop prevention combines the TTL with the route generation so a route change during flight cannot create a loop.
- Discovery is allowed only over an authenticated channel. Static tables are preferred for safety-relevant paths.
- Observability per route: received, sent, dropped by reason, errors by code, and a latency histogram.

## Backpressure

- Credit-based flow control for streams. The receiver grants credits; each message consumes one; a credit returns when the message is consumed, not when it is received.
- Bounded queues per peer and class: high watermark 75%, low 25%, hysteresis to avoid oscillation.
- Policy when full, per class: control blocks or returns busy; requests return throttled and are never silently dropped; notifications drop oldest and count; bulk pauses by credit.
- End-to-end pressure: a router that cannot forward returns an error instead of buffering without bound.
- Priority classes control, critical, bulk, with a starvation guard; per-peer memory budgets are explicit.

## Timeouts and Retries

| Timer | Typical default | On expiry |
|---|---|---|
| Connect | 2 s | Retry with backoff, bounded attempts |
| Handshake | 1 s | Close, log both version ranges |
| Request deadline | Caller-supplied, capped at 30 s | Return deadline_exceeded; no blind retry of a non-idempotent request |
| Idle keepalive | Ping every 5 s, 3 misses | Declare the link dead and reconnect |
| Stream inactivity | 10 s | Abort the stream and return outstanding credits |
| Bridge heartbeat | Every 100 ms, 5 misses | Declare the peer unresponsive and enter recovery |

- Deadlines propagate as absolute times when the header has room; a router discards an expired message instead of forwarding it.
- Retries use exponential backoff with full jitter: base 100 ms, factor 2, cap 5 s.
- Retry budget: at most 3 attempts, or 10% of traffic, whichever is lower.
- Retry only idempotent or deduplicated operations. A retried request without dedupe is a duplicate side effect waiting to happen.
- Every default is documented with its rationale; magic numbers without an owner are rejected.

## Error Mapping

One wire error structure: code (u32), class, layer, retry_after_ms (optional), human-readable detail, correlation id.

| Range | Layer | Examples |
|---|---|---|
| 0x0000 | Success | ok |
| 0x1000 | Transport | link down, checksum mismatch, truncated frame |
| 0x2000 | Protocol | bad version, unknown opcode, malformed header, no route |
| 0x3000 | Application | invalid argument, not found, busy, permission denied |
| 0x4000 | Security | unauthenticated, forbidden, replay detected |

Classes: RETRYABLE, TRANSIENT, PERMANENT, THROTTLED, UNKNOWN.

- Mapping tables exist at each boundary: wire code to host errno and back, wire code to log severity. A transport errno never leaks upward unmapped.
- Error strings are for humans; codes are the contract, and no code parses a message. Every code in the registry has one meaning and one owner.

## MPU-to-MCU Bridge Contract

Roles: the MPU-class host initiates control and owns lifecycle policy; the MCU-class peer owns real-time work and may be reset independently. Both sides keep the same contract version beside the source.

Transport options: shared memory rings plus a doorbell interrupt; mailbox registers; SPI or UART with DMA. Rings plus a doorbell are the default when both sides can share memory.

```text
control block (aligned 64):
  magic, version_major, version_minor, ring sizes and offsets,
  mpu_to_mcu_head, mpu_to_mcu_tail, mcu_to_mpu_head, mcu_to_mpu_tail,
  heartbeat_mpu, heartbeat_mcu, state, error_block_offset
ring A (MPU -> MCU): entries, power-of-two count
ring B (MCU -> MPU): entries, power-of-two count
optional large-buffer pool with a free list
error block: last fault code, PC, LR, stack pointer, dump offset, sequence
```

Ring discipline:

- One producer and one consumer per ring. The producer writes `head`; the consumer writes `tail`. Neither writes the other's index.
- Power-of-two entry count; index = counter & mask; counters are free-running u32 and wrap correctly.
- Entry header: length, type, sequence, flags; payload 8-byte aligned. Free space = tail - head - 1 entries; the sender checks before writing and never overwrites an unconsumed entry.
- A partial write is never published: the head index is the commit.

Memory barriers and cache:

- Producer: write the entry payload, then a release barrier, then publish head.
- Consumer: acquire barrier after reading head, then read the entry, then a release barrier before advancing tail.
- Name the primitive per architecture and per side; never say "a barrier". Either map the region non-cacheable or document exactly who cleans and invalidates which range and when - mixed ownership is a defect.

Doorbell:

- Level or edge triggered is stated; the sender sets, the receiver drains and then clears.
- A lost doorbell must not stall the link: poll every 10 ms as a fallback and count the recoveries.

State machine: RESET, BOOT, HANDSHAKE, UP, DEGRADED, RECOVERY. Each state names who may enter it, the allowed messages, and the exit condition.

Heartbeat and recovery:

- Both directions increment a counter every 100 ms; a peer declares the link dead after 5 missed beats and enters RECOVERY.
- Reset ownership is explicit per phase and the watchdog owner is named; the MPU controls the MCU reset line and the MCU may request a reboot.

Version negotiation: magic and version are checked before any ring access. A major mismatch enters safe mode with only ping, status, and reboot.

Crash dump: the MCU writes fault context into the reserved error block before reset; the MPU ships it with the matching symbol file, keyed by build id.

## Traffic Sniffing and Debugging

- Tap points: physical (logic analyzer on SPI, UART, or a parallel bus), kernel (socket monitor or driver trace), or software (loopback router).
- Decode with the production codec. A second parser will diverge and lie.
- Capture format: pcapng or a length-delimited log with direction, port, timestamp source, dropped-frame count, and sidecar metadata (firmware versions, configuration, capture point, clock offset).
- Metrics from a capture: sequence gaps, duplicate correlation ids, retry rate, latency percentiles, queue depth, checksum errors, drops by class.
- Replay a capture into the stack for regression after sanitizing payloads; debug levels run from counters (default) to event trace to a payload dump gated by a secrecy flag and never enabled in production images.

## Decision Rules

- Choose notify unless the sender must know the outcome.
- If the transport can reorder or drop, either state the weaker guarantee or add sequence numbers and reassembly. Do not assume.
- Design fragmentation before a message can exceed the MTU.
- Prefer a fixed header plus TLVs over casting C structs on the wire; every retry is paired with idempotency or dedupe.
- Write the backpressure policy per class before implementation.
- A bridge is a protocol, not a shared variable: version it, document the barriers, fault-inject it.
- Never let one peer's queue exhaust another peer's memory.
- Prefer the boring, documented protocol over the clever one.
- If a measurement is not in the report, the timing guarantee does not exist.

## Checklists

Wire format: magic, version, header length, payload length; endianness and fixed-width types stated; maximum frame size enforced before allocation; checksum coverage and algorithm stated; reserved bits zero on send and ignored on receive.

Semantics: every message type has a response rule and a retry rule; idempotency and duplicate handling defined; ordering guarantee stated per class.

Topology: addressing scheme and route table versioning; loop prevention and unknown-route behavior; discovery channel authenticated.

Flow: credits, watermarks, and drop policy per class; per-peer memory budget.

Timeouts: every timer has a default, an owner, and an expiry action.

Errors: error ranges and classes registered; boundary mapping tables exist.

Bridge: layout, ring indices, barriers, cache ownership; doorbell recovery, heartbeat, reset states, version handshake.

Debug: capture point, production codec, metrics, replay.

## Deliverables

- `protocol-spec.md`: requirements table, frame layout, semantics, addressing, flow control, timers, error registry.
- `bridge-contract.md`: MPU-to-MCU layout, disciplines, state machine.
- `error-registry.yaml`: code, class, layer, owner, meaning.
- `conformance-vectors/`: valid, boundary, malformed, and version-mismatch frames with expected results.
- `capture-guide.md`: tap points, decode steps, metrics.
- Measurement report: latency p50/p99 and throughput against budget.

## Acceptance Criteria

- Every message type has a documented response, retry, and ordering rule.
- Every error code is registered with a class and an owner.
- The parser rejects truncated, oversized, bad-checksum, and unknown-version frames without crashing or leaking memory.
- The bridge contract states barriers, cache ownership, doorbell recovery, heartbeat, reset states, and version negotiation.
- A capture decodes with the production codec and reconciles with counters.
- Measured latency and throughput meet or miss the budget with numbers.

## Validation Procedure

1. Round-trip codec tests against golden vectors.
2. Fuzz the parser with truncated and mutated frames under a memory checker.
3. Fault injection: drop, duplicate, reorder, delay, corrupt, reset.
4. Soak test at maximum message rate for 24 hours; watch queue depth and memory.
5. Bridge race tests: reset during transfer, lost doorbell, missed heartbeat, version mismatch.
6. Measure latency percentiles and throughput at the defined points.
7. Decode a real capture and reconcile sequence gaps against counters.

## Common Failure Modes

- Casting a C struct on the wire: padding and ABI changes silently break compatibility. Use explicit serialization.
- Trusting the length field before validation: allocation bomb. Cap first.
- Retrying without dedupe: duplicate side effects. Add a key or do not retry.
- Unbounded queue, or a missing barrier on one side: memory exhaustion or rare corruption under load. Bound the queue, document both barrier sides, and stress test.
- Cache maintenance by the wrong owner: stale or lost data. Assign ownership.
- Assuming the doorbell is reliable: a lost edge stalls the link. Add polling.
- Version checked only at connect: a stale peer after an update. Re-check on reconnect and reject mismatched majors.
- Two parsers: capture and production disagree. Keep one codec.
- Parsing error strings in code: brittle. Use codes only.
- Heartbeat counted but not acted on: a zombie link. Wire it to recovery.
- Notifications assumed reliable: lost events. Use requests or a stream when delivery matters.

## Guardrails

- No secrets in captures or logs; sanitize before sharing.
- No shared-memory access without bounds checks on every index and length.
- No busy-wait without a timeout.
- No timing claim without a measurement at the stated point.
- Authenticate peers before accepting routing updates, and validate every length before every copy.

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

Project-local:
- `references/frame-and-error-reference.md`: field constraints, version negotiation, error space, vector classes.
- `checklists/review.yaml`: wire-format, semantics, topology, flow, timers, errors, bridge, and debug gates.
- `templates/protocol-spec.template.md`: specification skeleton validated by `scripts/validate.py`.

No normative standard is mapped for this skill. Add identifiers, clause numbers, and applicability metadata only through an approved mapping, and never reproduce normative text.
