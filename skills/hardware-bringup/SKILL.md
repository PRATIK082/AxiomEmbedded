---
name: hardware-bringup
description: >
  Power-to-bootloader staging, golden captures, deviation logs. Use when
  powering new boards or debugging no-boot failures.
version: 1.2.1
domains: [all]
platforms: [mcu, mpu, soc, mpsoc]

axiom:
  dotted_name: axiom.legacy.hardware-bringup
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [legacy]

  related_skills: [axiom-embedded-firmware-bringup]
  checklists: [checklists/hardware-bringup-checklist.md]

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
# Hardware-Bringup skill

First-power to working-firmware: staged board validation, clock/power/clock-tree
verification, memory testing, peripheral checkout, and the bring-up report that
promotes a board from unknown to trusted. The sequence is evidence-gated: each
stage earns the next, and a board is trusted only as far as its recorded
measurements go.

## 1. Purpose and scope

**Purpose.** Prove the hardware matches its model (`hardware-architecture` HSI)
incrementally -- never powering a full system blind -- and deliver a board software
can trust with documented deviations.

**In scope.** Bring-up planning and staging, power-rail sequencing checks, clock
verification, JTAG/SWD connectivity, memory tests, peripheral loopbacks,
bootloader porting to new hardware, and the bring-up report.

**Non-goals.** Schematic design (see `hardware-architecture`) and production
test fixtures. Ends at a board running application firmware with a signed
bring-up report.

## 2. Normative sources (high confidence)

| # | Reference | Version / status | Scope | Source |
|---|-----------|------------------|-------|--------|
| 1 | JTAG IEEE 1149.1 | 2013 (3rd ed.) | Boundary scan, connectivity verification | `https://standards.ieee.org/ieee/1149-1/4244/` |
| 2 | ARM CoreSight | Current architecture spec | Debug/trace infrastructure for bring-up observability | `https://developer.arm.com/documentation/ihi0029/latest/` |
| 3 | JEDEC JESD47 | Current (stress-test-driven qualification) | Component stress methodology informing board-level stress | `https://www.jedec.org/standards-documents/docs/jesd-47` |

## 3. Staging rules -- earn each next step

1. **Power off: continuity and isolation.** With the supply disconnected,
   check every rail to ground for shorts, confirm polarity and protection-part
   orientation, and inspect for solder bridges or reversed connectors. A short
   found here costs minutes; found after power-up it costs boards.
2. **Current-limited power-up.** Set the supply to the intended voltage and a
   current limit below the expected draw. An unexpected draw is a stop, not a
   warm-up: power down and isolate before continuing.
3. **Rails at no load and at maximum load.** Measure every rail at its test
   point against the design tolerance, first unloaded, then at the intended
   maximum load. Check sequencing order, ripple, and regulator headroom at
   peak current. Do not proceed while a rail is out of tolerance.
4. **Reset reason and boot identity from firmware.** Read the reset cause and
   the boot identity (firmware name, version, hash) from the running firmware.
   A heartbeat LED is not identity.
5. **Debug access.** JTAG/SWD chain integrity, boundary-scan connectivity, and
   memory-mapped access to key registers -- the observation path for
   everything after.
6. **Clocks.** Oscillators and PLLs measured for frequency, stability, and
   jitter class before any synchronous peripheral is trusted.
7. **Memories.** SRAM/stack patterns, flash erase/program/verify, DRAM
   calibration and pattern tests at voltage and temperature corners.
8. **Programming path.** The production method must write, verify, and read
   back the image hash. A write without a verified read-back is not a
   programmed board.
9. **Buses and peripherals.** UART loopback -> timers -> GPIO -> buses (I2C/SPI
   at low speed first, then rated speed with captures) -> complex IP (Ethernet,
   USB, display). Exercise each interface with the minimal transaction the
   datasheet defines.
10. **Actuators last.** Verify the safe state (outputs disabled, relays open,
    drive inhibited) before the first motion, and keep an independent way to
    cut power.
11. **Bootloader.** Port the bootloader (`bootloader` skill) only onto a board
    that passed the earlier stages; two unknowns at once double the debug
    effort.

A stage passes only when its measurement is recorded with the instrument and
the date. At the power stage, also write the current budget down: per pin, per
port group, per regulator, and the board aggregate, which is smaller than the
sum of the parts. Peak draw decides, never average.

## 4. Rules

- Stop rules: an unexpected current draw, a rail out of tolerance, an
  unexplained reset, or a measurement that contradicts the datasheet stops the
  sequence. Record the observation before changing anything.
- One variable at a time: each stage passes in isolation before combining.
- Golden captures: scope/logic-analyzer traces of working rails, clocks, and
  buses archived as reference for regression when later stages misbehave.
  Every capture records the instrument, settings, board revision, and date.
- A pass on one unit is a unit result, not a production capability.
- Deviation log: every hardware surprise (wrong strap, weak rail, errata hit)
  recorded with software impact and disposition -- this log becomes the
  bring-up report appendix.

## 5. Release gates (blocking)

1. Every stage passes with measured evidence, or carries an approved
   deviation with a named approver and a date.
2. Bring-up report signed: measurements, golden captures, deviation log with
   dispositions, HSI corrections fed back to `hardware-architecture`.
3. Board revision uniquely identifiable by firmware at runtime (ID resistors,
   EEPROM, or OTP -- never "we know which batch this is").
4. The programming path has written, verified, and read back the image hash on
   the exact unit being released.
5. Every actuator has a verified safe state and an independent power cut.
6. Open questions are listed; none is silently closed by an assumption.

## 6. Verification of this skill (Phase 4 gate)

- References carry number + version + scope + URL (S2).
- Every stage row carries a measurement, the instrument, and the date, or an
  explicit NOT RUN with the reason.
- Evidence states stay separate: MEASURED, DATASHEET, DESIGN, NOT RUN,
  BLOCKED, UNVERIFIED. Nothing unmeasured is written as PASS.

## 7. Exact-board resolution and identity contract

Bring-up starts by proving which exact target is on the bench. Record an
identity contract: exact part number, board revision, module suffix, and
flash/RAM population. A marketing family name, a pin-compatible clone, or a
carrier board is not an exact match -- never map pins or quote limits from a
similar board.

Emit the resolution envelope before any measurement:

```yaml
resolution_status: resolved | needs-disambiguation | unsupported | profile-gap
board_id: <repository profile id or null>
identity:
  exact_part: <part number or unknown>
  board_revision: <revision or unknown>
  module_suffix: <suffix or unknown>
  flash_ram_population: <values or unknown>
required_disambiguators: []
evidence:
  physical_status: unverified
```

- `resolved`: one profile matches every required identity field; continue.
- `needs-disambiguation`: several profiles match, or a required field is
  missing; stop and ask, never silently pick a variant.
- `unsupported`: no profile matches; do not derive one from a similar board.
- `profile-gap`: the board is known but a required fact is undocumented;
  record the gap and treat dependent answers as unknown.

The envelope is a routing record, not hardware proof. `physical_status` stays
`unverified` until a photo, silkscreen read, measurement, or log from the
actual unit exists.

## 8. Datasheet facts

Record only what the document states, with page or section and the document
revision:

- One line per fact: value, condition, unit, page/section, revision.
- A typical value is not a limit; an absolute maximum is not an operating
  point; an application-note value is not a guaranteed operating condition.
- When two documents disagree, keep both, cite both revisions, and resolve
  explicitly or record an open question.
- A number without a source is an assumption and is labeled as one.

Facts this skill consumes: rail tolerance and sequencing, pin absolute maximum
and recommended operating ranges, clock accuracy and startup time, reset and
boot strap levels, flash/RAM timing, programming interface levels and timing,
and peripheral transaction formats.

## 9. Pin ownership and current budgets

One owner per pin. For every pin the plan lists: logical id, physical GPIO,
direction, bus, voltage domain, pull state, and owner.

- Reserved, strapping, flash, USB, ADC2, and input-only pins are constraints,
  not suggestions. Reuse requires exact-board documentation that approves it.
- Check level compatibility in both directions: a 5 V driver into a 3.3 V
  input needs shifting or division, and a shared ground does not fix a level
  mismatch; driving a 5 V input from 3.3 V is a separate question.
- Budget current per pin, per port group, per regulator, and for the board
  aggregate -- the aggregate limit is smaller than the sum of pin limits.
- Budget at the source: battery or supply, with converter efficiency and
  quiescent current included.

The plan is design evidence. Continuity, voltage, and current are hardware
evidence only when measured.

## 10. Design for test

Every rail, reset line, boot strap, bus, and programming interface gets a
probe-accessible test point with a silkscreen label. A test point inside a
connector shadow, under a shield, or on the far side of the board is not a
test point.

- Provide a fixture-friendly ground and keep the programming connector
  reachable with the enclosure fitted.
- Reserve a serial header for field diagnosis.
- State the intended test method: in-circuit test needs isolation resistors
  on nets the fixture would otherwise short; flying probe needs a pad, not a
  via.
- Add a way to inhibit actuators and to measure each rail's current.

## 11. Programming, serialization and jig records

Record per unit: programmer model and firmware, image hash, option bytes and
fuse state, readout-protection state, unit id, and date.

- The programming path must write, verify, and read back the image hash. A
  write-only jig is not evidence.
- Serialization: MCU unique id, EEPROM/NVS record, or printed label -- write
  once, read back, verify, and store the mapping outside the firmware source.
- A jig that provisions keys logs the unit id and the result, never the key
  material. Private keys are handled by the key-provisioning process, not
  copied into logs, filenames, or the repository.
- Keep jig logs append-only and reproducible: same input, same recorded
  result.

## 12. Common failure modes

| Symptom | Likely cause | First check |
|---|---|---|
| Rail collapses at boot | inrush or insufficient regulator headroom | current limit and startup waveform |
| Board resets randomly | supply sag or brownout | rail during the failing phase |
| Boot identity wrong | wrong image, stale flash, or wrong board revision | reset reason and read-back hash |
| Programming succeeds, boot fails | verify skipped or option bytes wrong | read-back hash and fuse map |
| Bus works at low speed only | capacitance or weak pull-ups | edges at rated speed |
| One unit passes, batch fails | design margin, not unit defect | spread of measurements across units |

## 13. Evidence vocabulary

- MEASURED: a number from an instrument on this unit, with instrument and date.
- DATASHEET: a number from a cited document, with page and revision.
- DESIGN: a planned value or calculation, not yet observed.
- NOT RUN: no attempt; state why.
- BLOCKED: attempted, but the prerequisite failed.
- UNVERIFIED: evidence is missing or contradictory.

Only MEASURED evidence can close a hardware gate. DATASHEET and DESIGN values
can justify a plan, never a pass.

## Wiring and integration verification (added 2026)
- Wiring verification checklist before power-on; annotated diagrams as evidence.
- Deviation log for any change from reference design.
- Cross-ref: axiom-hardware-aware-checks, axiom-validation-levels.






## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code. AI must not modify without human approval.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.



## Copyright-safe standards references

Identifiers and clause numbers only -- no normative text reproduced.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | (none declared) | LOW |


## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety/security-critical; requires human approval and impact assessment |
| HIGH | Significant impact; requires review |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

### Rule impact assignments

All rules in this skill default to MEDIUM unless marked CRITICAL or HIGH
in the rule ID -> clause map above.

## Deviation management

Any deviation must be recorded with: Rule ID, reason, file/location,
approver, and date. CRITICAL-rule deviations require safety-lead approval
and an impact assessment. Deviations are first-class artifacts, not comments.


## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified artifacts,
  evidence records, safety-critical code.
- **Gray zone** (AI assistant + HITL): AI plans and drafts; human decides and approves.
- **Non-critical zone** (AI unrestricted): documentation, examples, scaffolding, low-risk refactors.

