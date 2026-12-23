---
name: axiom-modbus-register-map-lifecycle
title: Modbus Register Map Allocation and Lifecycle
description: >
  Allocates a Modbus register map across coils, discrete inputs, input
  registers and holding registers, lints it for duplicates, overlaps,
  range overflows, type mismatches and bitfield collisions, validates the
  same semantics over RTU and TCP, defines watchdog fail-safe behavior for
  every writable output, and releases a versioned map with a change log.
  Use when designing or extending a Modbus slave, integrating a
  third-party master, reviewing a map before release, or debugging
  address, exception or transport differences. Not for CAN, UDS or DoIP
  diagnostics, and not for PLC control logic.
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [industrial]
platforms: [mcu, mpu]
axiom:
  dotted_name: axiom.industrial.modbus.register.map.lifecycle
  domain: industrial
  subdomain: industrial
  category: design
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: [axiom-bus-protocol-validation, axiom-iot-connectivity-stack, axiom-firmware-lifecycle, axiom-industrial-control-review]
  checklists: [checklists/review.yaml]
  templates: [templates/register-map-release.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [plan, design, implement, verify, release]
  standards: []
  artifact_types: [register map allocation sheet, lint report, protocol validation report, versioned register map]
  mcp_tools: []
  risk_level: high
  review_required: true
  safety_critical: false
  inputs: [device behavior specification, master requirements, table and data type definitions, transport settings]
  outputs: [allocated register map, lint report, RTU and TCP validation evidence, watchdog fail-safe table, versioned map with change log]
  required_tools: []
  optional_tools: []
---
# Modbus Register Map Allocation and Lifecycle

## Purpose

A register map is a long-lived interface contract between a device and
masters written by people who never see the firmware. A shifted address,
changed scale, or reordered 32-bit word silently corrupts commands and
measurements. This skill allocates the map deliberately, lints it
mechanically, validates identical semantics over RTU and TCP, defines what
every writable output does when communication dies, and versions every
change with a migration note.

## When to Use

- Designing the first register map for a Modbus slave.
- Extending or reviewing an existing map before a release.
- Integrating with a third-party master or a gateway.
- Debugging address off-by-one, exception codes, or RTU versus TCP
  differences.
- Defining or testing communication watchdog behavior.
- Changing a scale, unit, enum, or data type in a shipped map.

Near-miss triggers:
- Physical RS-485 signal integrity: the bus protocol validation skill owns the electrical layer; this skill covers framing and semantics.
- UDS, DoIP, or CAN diagnostics: use the diagnostics skills.
- PLC ladder logic behavior: out of scope.

## When Not to Use

- CAN, LIN, UDS, DoIP, or other non-Modbus protocols.
- Modbus gateway configuration as a network appliance task.
- Safety functions that rely on Modbus alone; a fieldbus command is never a
  safety function.
- Register map edits without a version and change log.

## Required Inputs

- Device behavior specification: meaning, unit, range, and update rate of
  each quantity.
- Master requirements: polled registers, write commands, timeouts.
- Data model decisions: table per item, data types, bitfields, word order.
- Unit identifier plan and transport settings (baud, parity, TCP port).
- Access policy: read-only, writable, command-only, status.
- Version policy: semver rules and the register that exposes the version.

## Optional Inputs

- The previous map and its change log.
- The master polling list or configuration export.
- Packet captures from RTU or TCP sessions.
- A Modbus simulator or a second device acting as master.
- The device fault and safe-state analysis.

## Prerequisites

- Actuator and output list with a safe state per output.
- Address space ownership agreed per subsystem so blocks do not collide.
- Test master, serial adapter, or TCP client available.
- The map stored in a machine-readable form (CSV or YAML), not only a
  spreadsheet picture.

## Allocation Sheet

Every row carries the same columns; unknown values are explicit, not blank.

| Column | Meaning | Rule |
|---|---|---|
| table | coil, discrete input, input register, holding register | One of four |
| address_pdu | Protocol address on the wire | 0-based, documented |
| address_model | Data model address shown to humans | State the offset |
| name | Unique snake_case identifier | No duplicates |
| data_type | bool, u16, s16, u32, s32, f32, bitfield, enum | Declared exactly |
| words | Number of 16-bit registers | Must match the data type |
| bit | Bit position for bitfields | Within 0 to 15 |
| scale | Engineering scale, if any | Non-zero |
| unit | Engineering unit, if any | Present for physical values |
| access | R, W, RW | Writable needs a safe state |
| default | Power-on value | Required for writable |
| min_max | Allowed range | Required for writable |
| enum_map | Value to meaning table | Complete or marked partial |
| word_order | For 32-bit types | Declared, never assumed |
| poll_class | fast, slow, event | Drives master timeout |
| safe_state | Value on communication loss | Required for actuator outputs |
| since_version | Map version that introduced it | Tied to the change log |
| deprecated | true or false plus reason | Removed only on a major bump |
| owner | Subsystem responsible | Never empty |

Address model notes:
- The four tables are separate spaces: coils (1-bit R/W), discrete inputs
  (1-bit R), input registers (16-bit R), holding registers (16-bit R/W).
- Human-facing 4xxxx numbering and on-the-wire PDU addressing differ by one
  in common conventions. Record both and never mix them in a test.
- Each table has 65536 addresses; a request has protocol limits on item
  count, so document any block that cannot be read in one request.

## Allocation Rules

- One block per subsystem, aligned to 16 or 32 registers, with reserved gaps for growth.
- A 32-bit value starts at an even address; word order is declared and tested (high word first is a common default).
- Bitfields pack inside one register; each bit has one meaning and no bit is allocated twice.
- A register has one meaning: no mode-dependent reuse; allocate a mode register plus separate fields.
- Command registers use a command plus argument pattern, with an echo or sequence counter for critical commands and a key where a wrong write is dangerous.
- Status is read-only (state, version, communication counters, uptime, reset cause, last error); one policy for read-only versus writable data is stated, reserved ranges are documented with intent and owner, and one address never carries two meanings across versions.

## Lint Rules

Lint runs on the machine-readable sheet and fails the build on errors.

| Rule | Severity | Condition |
|---|---|---|
| duplicate_address | ERROR | Same table and address declared twice |
| overlap | ERROR | Multi-word span intersects another span |
| range_overflow | ERROR | address + words - 1 exceeds 65535 |
| table_type | ERROR | Item type not valid for the table |
| function_mismatch | ERROR | Access not reachable by the table's function codes |
| unaligned_32bit | WARN | 32-bit item at an odd address |
| bitfield_overlap | ERROR | Two bitfields claim the same bit |
| bitfield_range | ERROR | Bit index outside 0 to 15 |
| missing_unit | WARN | Physical quantity without unit or scale |
| scale_zero | ERROR | Scale of zero |
| writable_no_range | ERROR | Writable item without min, max, default |
| writable_no_safe_state | ERROR | Actuator output without safe state |
| enum_incomplete | WARN | Enum missing values the firmware can emit |
| duplicate_name | ERROR | Two items share a name |
| reserved_collision | ERROR | Item inside a reserved range |
| unmarked_gap | WARN | Gap over the threshold with no reserved entry |
| missing_version_register | ERROR | Released map without a readable version |
| deprecated_in_use | WARN | Deprecated item still in the master poll list |

## RTU Validation

Physical and framing:
- RS-485 pair with termination at both ends and fail-safe bias; shared reference or isolation as designed.
- Baud, parity, stop bits, and data bits recorded and matched on both ends.
- Inter-character and inter-frame timing respected; above 19200 baud, fixed timing values are common practice, so record what the stack uses.
- CRC16 is computed over the whole frame and transmitted low byte first.

Functional tests:
- Read each table and compare values with the device; write, read back, and confirm every writable item.
- Invalid address returns exception 02; invalid value returns 03; unsupported function returns 01; device fault returns 04.
- Wrong CRC and wrong unit id produce no response (RTU is silent, not an exception); broadcast write is accepted with no response.
- Maximum-length request, fragmented frame, noise, and a broken frame behave correctly and do not corrupt the last valid state.
- Response timing stays inside the master timeout, including turnaround delay and retries.

## TCP Validation

- MBAP header: transaction id, protocol id 0, length, unit id, then the PDU; there is no CRC on TCP.
- The transaction id is echoed; a mismatch is a protocol error, not a reason to accept the response.
- Length field matches the PDU; split and coalesced TCP segments are reassembled correctly.
- Multiple concurrent connections are handled or explicitly refused; out-of-order and pipelined requests are matched by transaction id.
- Gateway mode maps the unit id to the RTU slave and returns exception 10 or 11 where the path fails; idle timeout, keepalive, and reconnect are tested.
- The same semantic suite from RTU runs over TCP; a PDU answer must be identical for the same request, with transport differences isolated to framing.

## Watchdog Fail-Safe Behavior

A communication watchdog is local to the device and independent of the
master.

| Register | Device | Safe value | Transition | Timeout | Recovery |
|---|---|---|---|---|---|
| 40010 | valve output | closed | linear ramp | 3 s | command required |
| 40011 | heater duty | 0 | immediate | 2 s | manual reset |
| 40012 | motor speed | 0 | controlled stop | 5 s | command required |

- Every writable actuator output declares a safe state, a transition
  (immediate or ramped), and a timeout.
- Hold-last is allowed only for non-actuator configuration, and is stated
  explicitly.
- The timeout is configurable within limits, but a stored value cannot
  disable the watchdog permanently without an explicit, logged action.
- Status exposes the watchdog state, trip counter, and last valid request
  timestamp.
- Safety-critical outputs also have a hardware interlock; Modbus is never
  the only path to a safe state.
- Test by unplugging the cable, stopping the master, corrupting frames, and
  restoring communication. Record output values and status at each step.

## Versioning and Change Log

- Map version follows semantic versioning: major for a breaking change
  (address, meaning, type, scale, unit, enum), minor for additions old
  masters can ignore, patch for documentation only.
- A readable version register always exists in a released map.
- Each change log entry records: date, map version, firmware version,
  change type, table, address, old value, new value, reason, compatibility
  impact, migration action, approver.
- Deprecation: mark the item, keep behavior for at least one major cycle,
  then remove with a major bump and an entry.
- A scale or unit change is always breaking; never ship it as a patch.
- Release freezes the sheet, exports the machine-readable map, and attaches
  the lint report and validation evidence.

## Execution Workflow

1. Restate the device, transports, master expectations, and output list.
2. Inventory every quantity: measurement, status, configuration, actuator,
   diagnostics.
3. Assign table, block, and address per subsystem with reserved gaps.
4. Define data types, scales, units, bitfields, and word order.
5. Fill access, defaults, ranges, enums, poll class, and safe states.
6. Run the linter and fix every ERROR; justify each accepted WARN.
7. Export the machine-readable map and keep the version register.
8. Validate over RTU: physical setup, framing, functional suite.
9. Validate over TCP with the same semantic suite.
10. Exercise the watchdog: pull the cable, corrupt frames, restore.
11. Update the change log and bump the version per the rules.
12. Release with lint report, validation evidence, and the master-facing
    map document.

## Tool Invocations

No MCP tool is required: allocation, linting, and transport validation are local procedures against the exported map and the test master.

- Lint the machine-readable map with the project linter before any review, so the sheet and the exported map cannot diverge.
- Validate a release document with `python scripts/validate.py <release.md>`; with no argument the bundled template is checked.
- Use `references/lint-rule-registry.md` for rule ids and dispositions and `checklists/review.yaml` as the release gate.
- Keep RTU and TCP captures beside the lint report so identical PDU answers can be diffed from evidence.
- A future MCP binding may read a device over Modbus and capture traffic; it must not write actuators outside a safe load or alter the released map.

## Decision Rules

- PDU address and human address are both written down, never inferred.
- A register has one meaning for the life of the map.
- Word order is declared and tested, never assumed from the platform.
- Same request, same PDU answer, regardless of transport.
- Every writable actuator has a safe state before it is writable at all.
- Any change a master can observe as different is a major bump.
- Lint errors block release; accepted warnings are recorded with reasons.
- A watchdog that can be disabled silently is not a watchdog.

## Checklists

- Allocation: one home per quantity, blocks aligned, gaps reserved, no mode-dependent reuse, command echo, version register.
- Lint: zero errors, every warn dispositioned, enum completeness reviewed, no reserved collisions.
- RTU: physical layer recorded, framing matched, CRC and unit id tested, exceptions 01/02/03/04 tested, broadcast and max length tested, timing within timeout.
- TCP: MBAP length and transaction id tested, split and coalesced segments, concurrent connections, gateway path, identical PDU answers.
- Watchdog: safe state per actuator, timeout and transition tested, status counters readable, independent interlock.
- Versioning: version register updated, change log complete, breaking changes major, deprecated items documented.

## Deliverables

- Register map allocation sheet (machine-readable plus human view).
- Lint report with ERROR/WARN disposition.
- RTU and TCP validation evidence with captures.
- Watchdog fail-safe table with test results.
- Versioned map release and change log.

## Acceptance Criteria

- Lint has zero errors and every warning has a disposition.
- RTU and TCP produce identical PDU responses for the same suite.
- Every writable actuator has a tested safe state and timeout.
- The version register matches the release and the change log explains
  every difference from the prior map.
- A master can implement the map from the released document alone.

## Validation Procedure

1. Parse the exported map and re-run the linter rules by hand on a sample.
2. Compare the allocation sheet against the device behavior spec; every
   quantity covered exactly once.
3. Run the RTU functional suite and record captures.
4. Run the TCP suite and diff PDU responses against RTU.
5. Run the watchdog tests and record outputs and timers.
6. Diff the new map against the previous version and check the version bump
   against the change types.
7. Human review for any accepted warning, deprecation, or breaking change.

## Common Failure Modes

- Off-by-one between 4xxxx display addressing and PDU addresses.
- A 32-bit value whose word order differs between master and slave.
- A scale changed in a patch release.
- Duplicate addresses across subsystems merged late.
- Overlapping bitfields inside one status register.
- A writable register without a range, so any value is accepted.
- A watchdog holding the last actuator command forever.
- RTU-only testing, then a TCP gateway exposes a different unit id path.
- CRC errors dismissed as noise when termination is actually missing.
- A deprecated register silently removed in a minor release.

## Guardrails

- No secrets in the map; keys and credentials are never registers.
- No writable safety output without an independent interlock.
- No destructive writes during validation without a safe load.
- Keep captures and logs as evidence; never rewrite history.
- Never claim a safety function from a fieldbus command.
- Never claim certification or compliance from this workflow.

## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts, evidence records, safety-critical code. AI must not modify these without an explicit human-approved change request.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; a human decides and approves each step. Includes architecture, requirements, and configuration that affects verification.
- **Non-critical zone** (AI unrestricted): documentation, examples, generated scaffolding, and low-risk refactors, subject to review.

## Copyright-safe standards references

Only standard identifiers, clause numbers, applicability metadata, and
project-authored interpretations are stored. Normative text is never
reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| MR-1 | (none declared) | MEDIUM |

## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety or security critical; human approval and impact assessment required |
| HIGH | Significant impact; review required |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

All rules in this skill default to MEDIUM unless the rule map marks them
HIGH or CRITICAL.

## Deviation management

Record every deviation as a first-class artifact with: Rule ID, reason,
file or location, approver, and date. CRITICAL-rule deviations require
safety-lead approval and an impact assessment. A deviation is never
recorded only as a code comment.

## References

Project-local:
- `references/lint-rule-registry.md`: MB rule ids, severities, and dispositions.
- `checklists/review.yaml`: allocation, lint, transport, watchdog, and versioning gates.
- `templates/register-map-release.template.md`: release document skeleton validated by `scripts/validate.py`.

No normative standard is mapped for this skill. Add identifiers, clause numbers, and applicability metadata only through an approved mapping, and never reproduce normative text.
