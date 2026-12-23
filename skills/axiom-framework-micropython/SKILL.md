---
name: axiom-framework-micropython
title: MicroPython Port Engineering
description: >
  Engineering procedure for MicroPython firmware and applications: exact port
  and board identity, mpremote workflows, REPL behavior, frozen modules, .mpy
  compatibility, heap fragmentation, a locked host environment, and an
  explicit serial device. Use when flashing, deploying to, or debugging a
  MicroPython board, or when a device fails after a firmware or module update.
  Not for CircuitPython, and not for pure host-side Python that never touches a
  board (near-miss: those are different runtimes and toolchains).
version: 1.0.0
author: PRATIK082
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu]
axiom:
  dotted_name: axiom.platform.framework.micropython
  domain: all
  subdomain: all
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [skill]
  related_skills: []
  checklists: [checklists/review.yaml]
  templates: [templates/deployment-manifest.template.md]
  scripts: [scripts/validate.py]
  lifecycle: [plan, implement, verify, evidence]
  standards: []
  artifact_types:
  - firmware image
  - frozen module manifest
  - deployment manifest
  - memory report
  - test log
  mcp_tools: []
  risk_level: medium
  review_required: true
  safety_critical: false
  inputs:
  - exact port and board variant
  - MicroPython firmware version
  - serial device identity
  - application module set
  - heap and feature requirements
  outputs:
  - reproducible host environment record
  - deployment manifest
  - heap and fragmentation report
  - test log
  required_tools: []
  optional_tools: []
---
# MicroPython Port Engineering

## Purpose

MicroPython runs on many ports and board variants that share a language but
differ in pins, memory, flash layout, frozen modules, and machine APIs. A
deployment is reproducible only when the port, board, firmware build, host
tools, serial device, and module set are all pinned. This skill makes those
identities explicit, keeps the host environment locked, stages deployment,
verifies .mpy compatibility, and measures heap behavior instead of guessing
at it.

## When to Use

- Flashing MicroPython firmware onto a board, or upgrading an existing one.
- Deploying or updating application modules over mpremote.
- A device works on a developer board but fails on the production board.
- Imports fail after a firmware change, or a .mpy file is rejected.
- Memory exhaustion or fragmentation appears after hours of runtime.
- A CI or lab script must talk to a board reliably and unattended.

## When Not to Use

- CircuitPython or another Python runtime with different module APIs.
- Host-only Python development with no device interaction.
- Bare-metal C firmware or an RTOS application.
- As a substitute for the port's own documentation and board pinout.

## Required Inputs

- Exact port and board variant (for example rp2/pico, esp32/ESP32_GENERIC,
  stm32/PYBV10, nrf/pca10040), with chip revision if known.
- MicroPython firmware version and build hash, or the source revision to
  build from.
- Host OS, Python version, and the pinned mpremote (and flashing tool)
  versions.
- Serial device identity: port name, serial number, and USB VID/PID.
- Application module set, plus which modules must be frozen.
- Heap, feature, and stability requirements.

## Optional Inputs

- Existing deployment manifest and device file listing.
- Frozen manifest (`manifest.py`) and its source revision.
- Memory logs from prior runs, including `gc.mem_free()` traces.
- Board schematic, pinout, and enabled feature flags (WiFi, Bluetooth,
  threading, USB).
- Recovery procedure and known-good firmware image.

## Prerequisites

- The exact board is physically reachable, and the serial port is not held by
  another program.
- A pinned host environment exists (virtual environment plus lock file).
- A backup of device files and configuration has been taken.
- The matching firmware binary and mpy-cross (if .mpy is used) are available.

## Execution Workflow

1. Identify the device exactly. Connect with an explicit serial device and
   read `sys.implementation`, `sys.platform`, `os.uname()`, and the unique chip
   or flash ID where available. Record the result. A board that looks like a
   Pico may be an RP2350 variant, and an ESP32 may have or lack SPIRAM.
2. Lock the host environment. Create a virtual environment with a pinned
   Python version, install mpremote and the flashing tool from a lock file
   with hashes, and record every version. Run offline if possible. Never rely
   on whatever packages happen to be installed globally.
3. Select the serial device explicitly. Enumerate ports (`mpremote connect
   list` plus the OS device list), map port name to serial number and board,
   and pass the device in every command. Never use an auto-connect shortcut in
   scripts. On POSIX, handle dialout/udev permissions; on Windows, handle
   driver and COM reassignment. Hold a lock file so two processes cannot own
   the port.
4. Back up device state. List the filesystem, copy every user file and
   configuration off the device, and record `boot.py`, `main.py`, secrets, and
   network configuration. Store the backup with the device identity.
5. Choose the exact firmware. Match port, board variant, chip, flash size,
   and feature flags. Verify the published hash. A firmware for a similar
   board may boot but expose wrong pins or a smaller heap.
6. Flash deliberately. Use the port's method: UF2 mass storage for rp2,
   esptool for esp32, DFU or probe for stm32, and so on. Decide explicitly
   whether to erase the whole flash (losing NVS and files) or preserve it.
   Record the command, the erase decision, and the resulting version string.
7. Establish the REPL contract. Know whether you are entering the friendly
   REPL, raw REPL, or raw-paste mode, and how flow control behaves. The
   friendly REPL is interactive and echoes; scripts use raw REPL through
   mpremote. Ctrl-C interrupts, Ctrl-D soft-resets (running `boot.py` then
   `main.py`), and Ctrl-A enters raw mode. Never parse a friendly REPL from an
   automated harness; use `mpremote exec` or `run` with explicit timeouts and
   exit codes.
8. Deploy in stages. Prefer `mpremote mount` for development, `mpremote run`
   for a single test module, and `mpremote fs cp` for staged deployment.
   Write to a temporary name, verify checksums, then rename into place. Keep a
   deployment manifest mapping every target file to its source revision and
   hash.
9. Decide frozen versus filesystem. Freeze stable libraries and hot code into
   firmware; keep configuration, certificates, and updatable application code
   on the filesystem. A frozen module cannot be patched without reflashing.
   After deploy, confirm which object was imported and from where (`__file__`,
   `module.__dict__`), because import resolution between frozen and
   filesystem modules depends on the build configuration.
10. Verify .mpy compatibility. A .mpy file is valid only for the MicroPython
    ABI that produced it: mpy version, sub-version, bytecode flags, and small
    integer configuration. Read the version from the device
    (`sys.implementation.mpy`) and use a matching mpy-cross. Never ship .mpy
    from another firmware release. When in doubt, freeze the source or deploy
    plain .py.
11. Measure heap and fragmentation. Record `gc.mem_free()`, `gc.mem_alloc()`,
    and the port's heap details at boot, after init, and at steady state. Run
    the workload long enough to see fragmentation: mark-sweep GC does not
    compact, so mixed allocation sizes leave unusable gaps. Reduce temporary
    strings, large transient buffers, dynamic imports, and per-iteration
    objects; prefer preallocated `bytearray`, `memoryview`, and fixed pools.
    A lower free-heap number after the same workload is a finding.
12. Test stability: repeated connect/disconnect, power cycles, watchdog
    resets, network dropouts, and a soak period. Record `machine.reset_cause()`
    after every unexpected reset.
13. Record evidence: device identity, firmware hash and version, host tool
    versions, serial port and lock record, deployment manifest, memory
    report, and test log.

## Tool Invocations

No MCP tool is required; `axiom.mcp_tools` is empty. The procedure runs with
local tools and this skill's companion validator.

- `mpremote` and the port's flashing tool, pinned in a locked host
  environment; every command names its serial device and holds the port lock.
- `python scripts/validate.py` (no arguments): self-check of this skill
  package (required sections, companion files, ASCII).
- `python scripts/validate.py <artifact>`: section and marker check for one
  deployment or memory record; run it before human review.
- `checklists/review.yaml`: gate list for the reviewer; each gate needs a
  recorded result.

## Decision Rules

- The exact firmware for the exact board is mandatory; "close enough" is a
  defect.
- Every command names its serial device. Auto-detection is allowed only for a
  human at a console, never in automation.
- One process owns the serial port at a time.
- Frozen modules are for stable code; the filesystem is for configuration
  and updatable application logic.
- .mpy files are version-locked to the firmware ABI. A mismatch is a blocker,
  not a warning.
- Measure heap behavior before optimizing; fragmentation is diagnosed from
  traces, not from intuition.
- The host environment is locked and recorded; an unpinned tool is an
  unreproducible result.
- Never deploy over an unbacked-up filesystem.

## Checklists

### Identity and host

- [ ] Port, board variant, chip, and firmware version recorded.
- [ ] Host OS, Python, mpremote, and flashing tool versions pinned.
- [ ] Virtual environment and lock file in use.
- [ ] Serial device mapped to a serial number, not a port order.
- [ ] Port lock in place; no other process connected.

### Firmware and flashing

- [ ] Firmware matches port, board, flash size, and features.
- [ ] Binary hash verified.
- [ ] Erase-versus-preserve decision recorded.
- [ ] Flashing command and result captured.
- [ ] Device boots and reports the expected version.

### Deployment

- [ ] Device filesystem backed up with identity.
- [ ] Deployment staged, checksummed, and renamed atomically.
- [ ] Deployment manifest maps files to revisions and hashes.
- [ ] Frozen versus filesystem decision documented.
- [ ] Import resolution verified after deploy.

### Compatibility and memory

- [ ] .mpy version read from the device and matched by mpy-cross.
- [ ] No .mpy from another firmware release.
- [ ] Heap measured at boot, after init, and at steady state.
- [ ] Fragmentation trend observed over a soak run.
- [ ] Allocation hot spots reduced or justified.

### Recovery

- [ ] BOOTSEL or bootloader entry procedure documented and tested.
- [ ] Known-good firmware and files available offline.
- [ ] Watchdog and safe-mode behavior understood.
- [ ] Reset causes logged.

## Deliverables

- Host environment record with pinned versions.
- Device identity record and serial mapping.
- Deployment manifest with hashes.
- Heap and fragmentation report.
- Test log including recovery steps.

## Acceptance Criteria

- The deployment can be reproduced from the recorded manifest and host lock.
- The device reports the expected port, board, and firmware identity.
- No .mpy ABI mismatch exists on the device.
- Heap stays above the agreed floor through the soak run.
- Recovery was exercised, not merely described.

## Validation Procedure

1. Rebuild the host environment from the lock file and confirm tool versions.
2. Deploy from the manifest to a second identical board and run the same suite.
3. Run an import matrix that lists every module with its origin and version.
4. Deliberately deploy one incompatible .mpy and confirm the failure is
   detected before release, then remove it.
5. Soak the workload and plot free heap over time; a monotonic decline is a
   leak, and a sawtooth with a falling floor is fragmentation.
6. Power-cycle, watchdog-reset, and bootloader-recover the board; attach the
   reset-cause log.

## Common Failure Modes

- Wrong board variant selected; pins or heap silently differ.
- .mpy compiled for another MicroPython release, failing at import or
  crashing at runtime.
- Auto-selected serial port in a script, talking to the wrong board.
- A stale mpremote process still holding the port.
- Pasting into the friendly REPL, with echo and indentation corrupting code.
- Heap exhaustion from repeated string concatenation or per-iteration
  objects; garbage collection cannot fix fragmentation.
- Frozen module stale after a source edit because firmware was not rebuilt.
- `boot.py` blocking on network or stdin, so the device never reaches the
  application.
- Filesystem corruption after power loss during a write.
- Host package drift changing mpremote behavior between runs.

## Guardrails

- No secrets in the deployment manifest or logs; redact credentials.
- No unsafe shell; every device path validated.
- Never bypass an approval gate to make a test green.
- Never claim certification or standards compliance from this procedure.
- Keep firmware and backup artifacts versioned outside the source tree.

## Three-zone autonomy

- **Core / evidence zone** (AI no access, human accountable): certified
  artifacts, evidence records, safety-critical code. An agent reads or writes
  here only inside a human-approved change request.
- **Gray zone** (AI assistant plus HITL): the agent plans and drafts; a human
  decides and approves each step. Architecture, requirements, and
  configuration that changes verification behavior belong here.
- **Non-critical zone** (AI unrestricted, subject to review): documentation,
  examples, generated scaffolding, low-risk refactors, tooling glue.

## Copyright-safe standards references

This skill declares no normative standard mappings. When mappings are added,
store only identifiers, clause numbers, applicability metadata, and
project-authored interpretations. Never reproduce normative text.

| Rule | Standard clause | Impact |
|---|---|---|
| R1 | (none declared) | MEDIUM |

## Impact tiers

| Tier | Meaning |
|---|---|
| CRITICAL | Safety/security-critical; requires human approval and impact assessment |
| HIGH | Significant impact; requires review |
| MEDIUM | Moderate impact; standard review |
| LOW | Minor impact; routine review |

### Rule impact assignments

Every rule in this skill is MEDIUM by default. A rule guarding firmware
identity, serial ownership, ABI compatibility, or memory safety may be
escalated to HIGH or CRITICAL only with an explicit rationale in the rule map.

## Deviation management

Record every deviation as a first-class artifact with: Rule ID, reason, file
or location, approver, and date. A CRITICAL deviation requires safety-lead
approval and an impact assessment. Deviations never live as code comments
only.

## References

- `references/overview.md`: scope, companion map, and standards policy.
- `references/mpy-and-heap.md`: .mpy ABI factors and fragmentation diagnosis.
- `scripts/validate.py`: package self-check and artifact validation.
- `checklists/review.yaml`: review gates.
- `templates/deployment-manifest.template.md`: deployment record template.
- `tests/evals.json`: evaluation scenarios.
- Standards: none declared; identifiers and project-authored interpretations
  only, never normative text.
