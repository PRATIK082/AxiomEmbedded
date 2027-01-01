---
name: debugging
description: >
  Complete embedded debugging standard covering reproducible diagnosis,
  toolchain and compiler selection, debug probes, serial/trace/bus/network
  observation, evidence-led fixes, updates and regression verification. Use
  when diagnosing, building, flashing, observing, fixing or verifying embedded
  hardware, firmware or toolchain failures.
version: 1.3.0
domains: [all]
platforms: [all]

axiom:
  dotted_name: axiom.legacy.debugging
  domain: all
  subdomain: legacy
  category: legacy
  maturity: production
  owner: axiom-embedded
  tags: [debugging, embedded, toolchain, probe, bus, verification, fix]

  related_skills: [axiom-trace-analysis, axiom-debugging-wizard]
  checklists: [checklists/debugging-checklist.md]
  templates: [templates/artifact.template.md]
  scripts: [scripts/validate.py, scripts/route_debug_request.py]

  lifecycle: [discover, plan, implement, verify, evidence]
  standards: [IEEE 1044, Arm CoreSight]
  standard_ids: []
  artifact_types: [report, manifest]
  mcp_tools: []

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs: [repository path, objective, constraints, target and tool context]
  outputs: [run report, run manifest, debug record]
  required_tools: []
  optional_tools: []
---
# Embedded Debugging Standard

This skill is original AxiomEmbedded content. It is one standard method for
embedded debugging: select the right tool subgroup, gather evidence, fix the
cause, update the project and verify the result without losing safety or
auditability.

## Purpose

Provide the single canonical debugging workflow for firmware, board, toolchain
and field failures. It turns an unordered user request into an explicit route:
request type, subgroup, tools, playbook, required inputs, actions and evidence.

The method is reproduce -> observe -> isolate -> explain -> fix/update ->
verify -> prevent. Silicon testimony, logs, bus traces and controlled
experiments outrank guesses. A fix without a regression check is incomplete.

## When to Use

- A build, compiler, linker or flashing step fails or produces wrong output.
- Firmware hangs, resets, faults, misses deadlines or corrupts memory/state.
- A debug probe, serial port, trace stream, CAN/FD bus or Ethernet path must
  be selected, brought up, observed or decoded.
- A request asks to reproduce, diagnose, fix, update, refactor, verify or
  report on an embedded issue.
- Multiple toolchains or hardware targets exist and the exact project, preset,
  probe or board must be discovered rather than guessed.

## When Not to Use

- As a substitute for product security authorization, functional-safety
  assessment, certification or hardware qualification.
- To access devices, probes, buses or networks outside the authorized scope.
- To invent register values, pin maps, linker regions or tool output.

## Required Inputs

- Objective and observable failure or requested change.
- Repository path or project artifact: CMakeLists/presets, Makefile,
  .uvprojx/.uvmpw, .eide/eide.yml, Cargo.toml, ESP-IDF/Zephyr workspace or
  vendor SDK project.
- Target context: board, SoC/MPU/MCU, revision, debug probe/interface,
  power/safety constraints and any prior evidence.
- Scope boundary: authorized bench, simulator or environment only.

## Optional Inputs

- Build logs, map/ELF files, core dumps, crash registers, watchdog reset cause,
  RTT/SWO/ITM captures, serial logs, logic analyzer or CAN/Ethernet captures.
- Probe and debugger versions, compiler flags, tool versions, environment and
  reproduction rate.
- Existing run manifest, trace report or known-good baseline.

## Request Intake and Router

First classify the request, then select subgroups. The deterministic helper
`scripts/route_debug_request.py` returns a JSON route; a human can refine it.

| Request type | Typical request | Primary subgroups | First action |
|---|---|---|---|
| reproduce | "cannot reproduce", "record a failing case" | SG-OBSERVE, SG-PROBE | Capture baseline and exact repro conditions |
| diagnose | "HardFault", "hang", "reset", "bug" | SG-PROBE, SG-OBSERVE | Attach, read state, run fault playbook |
| build | "compile error", "link error", "wrong size" | SG-BUILD | Discover project/toolchain and capture build log |
| observe | "serial garbage", "CAN bus off", "trace" | SG-OBSERVE | Discover interface and capture bounded traffic |
| fix | "fix it", "patch", "root cause" | SG-BUILD, SG-PROBE, SG-FIX | Secure evidence, form hypothesis, minimal fix |
| update | "update to new SDK", "migrate" | SG-BUILD, SG-FIX | Establish baseline, then change one variable |
| verify | "prove it is fixed", "regression" | SG-OBSERVE, SG-FIX | Re-run repro, negative cases and regressions |
| report | "summarize", "evidence" | SG-FIX | Fill debug record and acceptance checklist |

Selection rules:
1. Missing target, project or interface -> ask one concise question; do not
   guess among multiple projects, presets, probes or boards.
2. Build failures select SG-BUILD first; do not attach a debugger until the
   image is valid.
3. Unknown hardware/probe mapping selects SG-PROBE discovery (probe scan,
   target voltage/connect, reset policy).
4. Bus/network symptoms select SG-OBSERVE, with bus termination, bit timing,
   sampling and physical layer checked before protocol decoding.
5. Unsafe requests (mains/energized power, unauthorized RF, bypassing safety
   interlocks, writing production devices) stop and return a boundary notice.

## Subgroup Catalog

### SG-BUILD: compiler and toolchain

Covers project discovery, configure, build, rebuild, clean, size and artifact
export. Canonical details: `references/toolchain-matrix.md`.

| Toolchain / IDE | Discovery | Build / artifact path | Key checks |
|---|---|---|---|
| GCC + CMake/Ninja/Make | CMakeLists.txt, CMakePresets.json | configure, build, clean, size; ELF/HEX/BIN | preset required when multiple; toolchain file |
| Keil MDK | .uvprojx/.uvproj/.uvmpw, targets | UV4 build/rebuild/clean; AXF/HEX | target, pack, scatter file, armclang/armcc |
| EIDE | .eide/eide.yml, configs | build/rebuild/clean/size | config selection, toolchain path |
| IAR Embedded Workbench | .ewp/.eww | build/rebuild; OUT/HEX | config, iccarm/ilinkarm, map |
| LLVM/Clang + lld | CMake/Make, clang --target | build; ELF/HEX | target triple, linker script |
| ESP-IDF / Zephyr / STM32Cube / nRF / TI SDK | sdkconfig, west west.yml, Cube project, sysbuild | SDK build/size/flash | SDK/toolchain version and board |
| PlatformIO | platformio.ini, environments | run/build/clean/size | environment and board selection |
| Rust embedded | Cargo.toml, .cargo/config | cargo build/size; ELF/BIN | target and linker settings |

Compiler/linker evidence rules:
- Capture exact compiler, linker, CMake/SDK versions and command line.
- Debug builds prefer -g3, -Og (or -O0), -fno-omit-frame-pointer, optional
  -fstack-usage; reproduce release-only failures with -O2/-Os and optimization
  barriers where needed.
- Inspect ELF sections, symbols, map file, stack usage and size delta with
  nm/objdump/readelf/objcopy/fromelf or SDK size tools; preserve build hashes.
- Linking failures: check memory regions, alignment, sections, entry, library
  order, weak symbols, missing startup/vector files and cross-version ABI.

### SG-PROBE: debug probes and debuggers

Covers probe discovery, connect, halt/resume/step, register/memory access,
breakpoints, flashing, resets and debug server setup. Canonical details:
`references/probe-and-debugger-matrix.md`.

| Tool | Discovery / connect | Common operations | Evidence to save |
|---|---|---|---|
| J-Link | probe list/info, interface speed | flash, reset, halt/go, regs, mem, RTT, SWO, GDB | probe info, target log, RTT/SWO log |
| OpenOCD | adapter and target/board cfg | probe, target list, flash, GDB server, ITM/SWO, semihosting | config, adapter info, server log |
| probe-rs | probe list, target info | flash, erase, reset, mem, attach/run, RTT, GDB | probe/target version, RTT log |
| GDB/LLDB | remote target or simulator | attach, breakpoints, watchpoints, backtrace | backtrace, memory/register dump |
| pyOCD / ST-Link / CMSIS-DAP / DAPLink | probe scan | flash, reset, GDB server, SWO | probe firmware version |
| TRACE32 / Keil / IAR debugger | target config | trace, breakpoints, memory, timing | trace export and settings |

Probe safety: verify target voltage and reference, use the correct interface
(SWD/JTAG), set connect-under-reset when the image disables debug pins, avoid
hot-plugging powered boards and never erase/write without explicit consent.
If debug access is locked, report lifecycle/protection state rather than
attempting an unauthorized bypass.

### SG-OBSERVE: serial, trace, bus and network tools

Covers low-bandwidth logs and high-bandwidth bus/trace observation. Canonical
details: `references/observation-and-bus-tools.md`.

| Domain | Tools | Minimum checks | Evidence |
|---|---|---|---|
| UART/serial | minicom, pyserial, serial terminal | port, baud, data bits, parity, flow control | timestamped raw/hex log |
| Terminal/session | SSH, local process, serial session | device and user scope | session transcript |
| Trace | RTT, SWO, ITM, ETM, semihosting, logic analyzer/sigrok | pin/DMA setup, buffer size, overflow | trace file + metadata |
| CAN/CAN-FD | SocketCAN/can-utils, python-can, PCAN/Vector/SLCAN, DBC decoders | bitrate/sample point, termination, bus state | ASC/BLF raw log + decoded log |
| Ethernet/IP | tshark/tcpdump, ping/traceroute, interface stats | interface, filter, capture length | pcap/pcapng + stats |
| I2C/SPI | logic analyzer, protocol decoder | voltage, clock, chip select, decoding | capture + timing notes |

Observation rules: bound capture size; record timestamp source and timezone;
separate physical-layer faults from protocol and application faults; check
grounding, termination, common-mode and power noise before decoding. For
serial garbage check baud/clock/parity framing first; for CAN bus-off inspect
error counters, bit timing, stub lengths and termination (120 ohm at ends).

### SG-FIX: fix, update and verification

Covers hypothesis, minimal change, update/migration and regression proof.
Canonical playbooks: `references/fault-playbooks.md`.

- State one testable hypothesis with expected observation and failure signal.
- Change one variable at a time; preserve before/after logs and diffs.
- Prefer the smallest source change; avoid masking symptoms or disabling
  validations. Never weaken watchdog, memory protection or security controls.
- Updates/migrations: establish baseline and known-good image, then update one
  toolchain/SDK/OS component at a time with rollback path.
- Verify with the original repro, a negative case, boundary timing and existing
  regression tests; record exact build hash and environment.

## Toolchain and Debug Configuration

- Prefer explicit project discovery output before invoking any action. Show
  the selected project, preset, target, probe and command; stop on ambiguity.
- Build with warnings visible; do not silence warnings to force a pass.
- For optimized images keep a debug symbol map; compare map delta and stack
  usage before/after. Use -Og for diagnosis when timing permits.
- When flashing, confirm image address/offset, erase range, readback hash and
  reset vector; keep a recovery image or boot mode path.
- Capture version strings for compiler, linker, probe firmware, debugger and
  runtime; environment drift is a common false root cause.
- Tool wrappers should return structured paths (ELF/HEX/BIN/map/log), commands,
  exit codes and readiness status; never hide failures in formatting.

## Execution Workflow

1. **Intake and scope.** Normalize the request, identify authorized target,
   safety constraints and missing inputs. Select request type and subgroups.
2. **Discover.** Locate project files, compiler/toolchain, presets/targets,
   debug probe, board, clocks/pins, power source and transport interfaces.
   Record tool availability and versions; stop if prerequisites are missing.
3. **Baseline.** Build a reproducible baseline, preserve logs, hashes and
   known-good image. Reproduce the failure; quantify rate and conditions.
4. **Observe.** Attach minimal instrumentation; capture registers, fault/status
   registers, reset reason, watchdog/brownout flags, trace, serial and bus
   traffic. Avoid perturbing timing while observing.
5. **Isolate.** Bisect by time, space, configuration, code revision, build
   flags, board and cable. Separate software, toolchain, probe, power, signal
   integrity and protocol layers.
6. **Explain.** Form hypotheses, predict observations, run discriminating
   experiments; record what was ruled in/out. Use IEEE 1044 anomaly categories
   as identifiers only.
7. **Fix or update.** Apply the minimal reviewed change, or controlled update
   with rollback. Document evidence, risks and deviations.
8. **Verify.** Repeat original repro, negative/edge cases, regression suite,
   timing/load checks, and power/warm/cold reset where relevant. Confirm no new
   warnings, size overflow or observability regressions.
9. **Prevent and report.** Add regression test, checker, trace/logging or
   checklist update. Produce the debug record and run manifest.

## Tool Invocations

- `python skills/debugging/scripts/route_debug_request.py "<request>" --format json`
  to obtain subgroups, tools, playbooks and required inputs.
- `python skills/debugging/scripts/validate.py <debug-record.md>` before
  delivery; use `references/tool-install-and-safety.md` for prerequisites.
- Use tool-specific commands only after discovery confirms exact project,
  target and probe. Dry-run destructive operations where supported.
- If MCP skill tools are available, `run_skill` dry-run first and
  `validate_skill` as a release gate.

## Decision Rules

- Ambiguous project/preset/probe -> ask; never guess.
- Build failure before debugging; valid ELF and symbols before trace analysis.
- Hardware reset/clock/power fault beats software hypothesis until register
  evidence proves otherwise; compile-and-retry is a build aid, not proof.
- No fix without evidence; no update without baseline and rollback; no verify
  without original repro plus negative/regression coverage.
- Stop on safety interlocks, unauthorized scope, destructive erase without
  consent, unstable power or unexplained physical heating.

## Fault Playbooks (summary)

| Symptom | First checks | Escalation evidence |
|---|---|---|
| HardFault/bus fault | fault registers, stack frame, vector, MPU/MMU | stacked registers + map/ELF + trace |
| Watchdog/reset loop | reset cause, watchdog/brownout/POR flags | power rails, reset pin, boot trace |
| Boot hang | boot pins, clocks, image vector/entry, log level | boot trace and memory map |
| Stack/memory corruption | stack usage, canaries/MPU, bounds, ISR nesting | corrupted dump + access sequence |
| Peripheral timeout | clocks/enable, IRQ priority, DMA, errata | register state + logic capture |
| CAN/FD bus-off | termination, bit timing, error counters, ground | raw log + scope timing |
| UART framing | baud/clock, parity/framing, ground, noise | raw bytes + signal capture |
| OTA/update failure | signature/version/rollback, transport, flash erase | server/client logs + image hash |

## Workflow

As Execution Workflow: intake -> discover -> baseline -> observe -> isolate ->
explain -> fix/update -> verify -> prevent/report. The router selects the
subgroup; the playbook defines the experiment; the checklist gates delivery.

## Deliverables

- Debug record using `templates/artifact.template.md`: Target and Toolchain,
  Request and Scope, Reproduction, Evidence and Hypotheses, Root Cause, Fix or
  Update, Verification, Prevention, Deliverables, Acceptance Criteria.
- Run manifest with commands, versions, hashes, timestamps, before/after
  evidence, safety notes, reviewer and open risks.
- Regression test/checker or prevention action, and any requested patch/update.

## Acceptance Criteria

- Target, toolchain, probe and interface are explicitly recorded.
- Failure was reproduced, or absence of repro is justified with evidence.
- Every hypothesis has evidence; root cause is consistent with all symptoms.
- Fix/update is minimal or scoped, with rollback and deviations recorded.
- Original repro, negative case and regression checks pass; commands re-runnable.
- `scripts/validate.py` reports OK and independent review is recorded.

## Acceptance

- Debug record passes validator, checklist is complete, evidence hashes match
  the manifest, and reviewer confirms root cause and verification.

## Validation Procedure

1. Route the request with `scripts/route_debug_request.py`.
2. Execute the selected subgroup tools and save evidence artifacts.
3. Run `python skills/debugging/scripts/validate.py <record>`.
4. Run `python scripts/validate_skills.py --skill debugging`.
5. Confirm checklist and reviewer sign-off; attach run manifest.

## Common Failure Modes

- Guessing a project/preset/probe instead of discovering it.
- Debugging optimized/unsymbolized code without a plan.
- Treating a symptom (reflashed reset) as a root cause.
- Ignoring physical layer, power, clock, probe firmware or cable faults.
- Fixing one symptom and introducing timing/size/regression failures.
- Capturing unbounded high-speed trace and losing decisive early events.

## Guardrails

- Work only within authorized scope; no sideloading to production devices.
- No secrets or personal data in logs/evidence; redact before sharing.
- Do not bypass safety interlocks, security lifecycle controls or watchdogs.
- Do not invent data, tool versions or test results.
- No certification/safety claim from a heuristic check.

## References

- `references/request-router.md`: request types and subgroup routing.
- `references/toolchain-matrix.md`: compiler and project discovery matrix.
- `references/probe-and-debugger-matrix.md`: probe/debugger capability matrix.
- `references/observation-and-bus-tools.md`: serial, trace, CAN and Ethernet.
- `references/fault-playbooks.md`: symptom playbooks and stop conditions.
- `references/tool-install-and-safety.md`: prerequisites and safety.
- `references/standard-map.md`: standards identifiers and clause map.

## Copyright-safe standards references

No normative text from any standard is reproduced. Only identifiers, clause
numbers, applicability metadata and project-authored interpretations are
stored; verify against the cited edition.

| Rule ID | Standard / clause | Impact tier |
|---|---|---|
| dbg-anomaly-taxonomy | IEEE 1044-2009 anomaly classification taxonomy | LOW |
| dbg-trace-identifiers | Arm CoreSight ETM/ITM trace architecture (identifiers only) | LOW |
| dbg-evidence-first | IEEE 1044-2009 investigation and closing evidence | HIGH |
| dbg-no-unsupported-claim | AxiomEmbedded verification rule | HIGH |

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
| dbg-anomaly-taxonomy | LOW |
| dbg-trace-identifiers | LOW |
| dbg-evidence-first | HIGH |
| dbg-no-unsupported-claim | HIGH |

## Deviation management

Any deviation from this rule or standard is recorded as a first-class artifact:
Rule ID, reason, file/location, approver and date. Deviations are reviewed,
not left as code comments, and never bypass a safety/security gate silently.

## Builder + reviewer pairing

The builder produces the debug record, patch/update and evidence. An
independent reviewer checks reproduction, evidence integrity, root cause,
safety boundaries and regression coverage before acceptance.

## Three-zone autonomy

- Core / evidence zone: safety/security-critical code, release baselines and
  certified artifacts require human approval; AI does not act autonomously.
- Gray zone: architecture, thresholds, safety-impacting fixes and verification
  configuration need a human decision before acceptance.
- Non-critical zone: diagnostics notes, helper scripts, docs and low-risk
  refactors may proceed autonomously with post-review.
