# Protocol Specification

- protocol: mpu-mcu-control
- version: 1.0.0
- date: 2026-03-08
- owner: platform-ipc

## Peers and Requirements

- peers: MPU host and MCU peer, one link
- roles: MPU initiates control and owns lifecycle; MCU owns real-time work
- transport: shared memory rings plus a doorbell interrupt
- mtu: 512 B
- latency_budget: p99 2 ms request to response
- throughput_target: 2000 messages per second
- failure_modes: peer reset, lost doorbell, corrupted frame, overload, partial write
- security_boundary: messages never cross a privilege boundary; no secrets in payloads

## Frame Layout

| field | size | purpose |
|---|---|---|
| magic | 2 B | constant, catches endianness and mis-framing |
| version_major | 1 B | incompatible changes only |
| version_minor | 1 B | backward-compatible additions |
| flags | 1 B | message type bits, other bits zero on send and ignored on receive |
| header_len | 1 B | allows header growth |
| opcode | 2 B | method or event identifier |
| sequence | 4 B | per-sender monotonic counter |
| correlation | 4 B | echoed from request to response |
| payload_len | 2 B | payload bytes only, header excluded |
| header_crc | 2 B | optional where the transport is reliable |
| payload | N B | TLV or schema-defined body |
| payload_crc | 4 B | over the payload |

## Versioning

- major_policy: incompatible changes only; advertise min and max at connect and re-check on reconnect
- minor_policy: additions an old peer can ignore; unknown TLVs are skipped
- unknown_opcode: error reply for a request, counted drop for a notification

## Message Semantics

| type | response | delivery | retry |
|---|---|---|---|
| request | exactly one | at-most-once by default | only with dedupe |
| response | none | one per correlation id | never |
| notify | none | at-most-once | never, may drop under pressure |
| stream chunk | final acknowledgement | ordered under one correlation id | whole stream or nothing |

## Routing

- addressing: domain 2 B, service 2 B, instance 2 B; opcode selects the method
- route_table: versioned with a generation counter, reloads without dropping in-flight messages
- loop_prevention: TTL starting at 8, decremented per router, combined with the route generation
- discovery: authenticated channel only; static tables for safety-relevant paths

## Flow Control

- credits: receiver grants, consumed on processing, returned when the message is consumed
- watermarks: high 75 percent, low 25 percent, hysteresis
- drop_policy: control blocks or busy, requests throttled, notifications drop oldest and count, bulk pauses
- memory_budget: 64 KiB per peer, explicit per class

## Timers and Retries

| timer | default | owner | on_expiry |
|---|---|---|---|
| connect | 2 s | initiator | retry with backoff, bounded attempts |
| handshake | 1 s | both | close and log both version ranges |
| request deadline | caller supplied, cap 30 s | caller | return deadline_exceeded, no blind retry |
| idle keepalive | ping 5 s, 3 misses | both | declare link dead and reconnect |
| stream inactivity | 10 s | receiver | abort stream and return credits |
| bridge heartbeat | 100 ms, 5 misses | both | enter RECOVERY |

## Error Registry

| code | class | layer | owner | meaning |
|---|---|---|---|---|
| 0x0000 | - | success | protocol-team | ok |
| 0x1001 | RETRYABLE | transport | link-team | checksum mismatch |
| 0x1002 | TRANSIENT | transport | link-team | truncated frame |
| 0x2001 | PERMANENT | protocol | protocol-team | unknown opcode |
| 0x2002 | TRANSIENT | protocol | protocol-team | no route |
| 0x3001 | PERMANENT | application | service-team | invalid argument |
| 0x3002 | THROTTLED | application | service-team | busy |
| 0x4001 | PERMANENT | security | security-team | forbidden |

## Bridge Contract

- control_block: magic, versions, ring offsets and sizes, head and tail indices, heartbeats, state, error block, aligned 64
- rings: one producer and one consumer per ring, power-of-two entries, head publish is the commit
- barriers: release before publishing head, acquire after reading head, release before advancing tail, named per architecture and side
- cache_ownership: MPU region mapped non-cacheable; MCU documents which range it cleans and invalidates
- doorbell_recovery: poll every 10 ms as a fallback and count recoveries
- heartbeat: both directions every 100 ms, 5 misses enters RECOVERY
- reset_states: RESET, BOOT, HANDSHAKE, UP, DEGRADED, RECOVERY with entry, allowed messages, and exit condition
- version_handshake: magic and version checked before any ring access; major mismatch enters safe mode
- crash_dump: error block with fault code, PC, LR, SP, build id, shipped with matching symbols

## Debug and Capture

- tap_points: physical bus analyzer, kernel driver trace, software loopback router
- capture_format: pcapng with direction, timestamp source, dropped-frame count, and sidecar metadata
- codec: the production codec only, never a second parser
- metrics: sequence gaps, duplicate correlation ids, retry rate, latency percentiles, queue depth, drops by class

## Conformance Vectors

- valid: 12 frames covering every message type
- boundary: 8 frames at maximum size, empty payload, maximum sequence
- malformed: 10 frames with truncated, oversized, and bad-checksum content
- version_mismatch: 4 frames with a newer minor, an unknown major, and reserved bits set
