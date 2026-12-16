---
name: axiom-framework-zephyr
title: Zephyr RTOS Framework Engineering
description: >
  Engineering guide for Zephyr RTOS projects: devicetree, Kconfig, west build
  and flash, drivers API, workqueues, threads, power management, logging, shell,
  testing with ztest, and portability across boards. Hardware-aware: board
  definitions and pin constraints. Use when framework zephyr tasks arise in all
  projects.
version: 1.2.1
author: PRATIK PATIL
license: Apache-2.0
domains: [all]
platforms: [mcu, mpu, soc]

axiom:
  dotted_name: axiom.platform.framework.zephyr
  domain: platform
  subdomain: zephyr
  category: implementation
  maturity: experimental
  owner: axiom-embedded
  tags: [framework, zephyr, rtos]

  related_skills: [axiom-hardware-aware-checks, axiom-embedded-firmware-bringup]

  lifecycle: [requirements, architecture, design, implementation, integration, verification, validation, release]
  standards: []
  artifact_types: [devicetree overlay, Kconfig, west project, driver, test suite]
  mcp_tools: [run_skill, validate_skill]

  risk_level: medium
  review_required: true
  safety_critical: false
  inputs:
  - repository path
  - target files
  - objective
  - constraints
  - board profile
  outputs:
  - run report
  - run manifest
  required_tools:
  - validate_skill
  optional_tools:
  - run_skill
---
# Axiom Zephyr RTOS Framework Engineering

## Purpose
Provide engineering guidance for projects built on Zephyr RTOS: how to use devicetree and Kconfig, build and flash with west, use the drivers API, workqueues and threads, manage power, use logging and shell, test with ztest, and maintain portability across boards. The skill is hardware-aware: board definitions and pin constraints are checked before code generation.

Scope: framework engineering (platform). Maturity: experimental. This skill is original AxiomEmbedded content.

## When to Use
- A Zephyr-supported board has been selected and the project needs structured engineering guidance.
- Reviewing or refactoring a Zephyr project for build, device, or resource issues.
- Implementing drivers, overlays, or power management.
- Setting up reproducible west builds and ztest suites.

## When Not to Use
- As a substitute for safety certification or qualified security review.
- For boards without Zephyr support unless adding a board port is in scope.
- When a different RTOS or framework is mandated by the product requirements.

## Required Inputs
- Repository path and target file list.
- User objective and constraints.
- Board profile: board name, SoC, flash/RAM, pin capabilities.
- Intended peripherals and interfaces.

## Optional Inputs
- Existing overlays, Kconfig fragments, driver code.
- West manifest and module notes.
- Performance, memory, and power budgets.

## Prerequisites
- `axiom doctor --skip-tests` green.
- Zephyr SDK and west installed.
- Hardware profile declared (see axiom-hardware-aware-checks).

## Execution Workflow
1. Normalize request: objective, scope, constraints, board profile.
2. Resolve the workspace before reading code: `west topdir`, `west manifest --path`, `west list`. Record Zephyr revision, SDK/toolchain version, board qualifier, application, overlay set, and build directory.
3. Inspect repository context and existing Zephyr artifacts.
4. Validate board and pin constraints against the hardware profile.
5. Select devicetree overlay and Kconfig configuration.
6. Implement drivers, threads, workqueues, and power management.
7. Build pristine into a disposable directory; capture output.
8. Verify the resolved outputs, not only the inputs: `build/zephyr/.config`, `build/zephyr/zephyr.dts`, the generated devicetree header, and ROM/RAM reports.
9. Test with ztest and shell where applicable.
10. Validate structurally and semantically; record the verification-ladder stage for every claim.
11. Produce traceability and review evidence.
12. Summarize assumptions, risks, next actions.

## Tool Invocations
- `run_skill` with structured context; dry-run before writes.
- `validate_skill` must pass before release use.
- MCP tools: run_skill, validate_skill.

## Decision Rules
- Board must be a supported Zephyr board or a documented custom port; a board family name or legacy alias is not a verified target.
- Generated build outputs are ground truth over hand-written fragments: `.config` over `prj.conf`, `zephyr.dts` and the generated header over overlays.
- Never force-select a Kconfig symbol to silence a dependency warning.
- Devicetree changes must be in overlays, not core board files, unless porting.
- Kconfig must be minimal and documented.
- Thread priorities and stack sizes must be justified and tested.
- Drivers must use the devicetree spec API and the Zephyr driver API.
- API code must state the Zephyr/SDK version it was written against.
- Power management must be tested on hardware.
- Tests must run in CI or on target with recorded results.
- A compile is not a physical operation: it proves neither upload, nor hardware behavior, nor runtime.

## Workflow
Follow Execution Workflow. Record the board qualifier, resolved versions, overlay set, Kconfig outcome, thread table, build/flash commands, retained artifacts, and test results in the run manifest.

## Deliverables
- Devicetree overlay and Kconfig fragments.
- `board-profile.md` (board qualifier, SoC, revision, pins, capabilities).
- `thread-table.md` (threads, priorities, stacks, high-water marks).
- `build-flash.md` (west commands, resolved versions, retained artifacts).
- `test-report.md` (ztest/twister results and backend).
- Run manifest under `.axiom/runs/<timestamp>/axiom-framework-zephyr/`.

## Acceptance Criteria
- Board qualifier, revision, and pin map declared and conflict-free.
- Build succeeds pristine and warnings are reviewed.
- `.config` and `zephyr.dts` inspected; no force-selected symbols; no orphan aliases.
- Thread stacks and priorities documented and tested.
- ROM/RAM outcome stated with margin, not a bare "fits".
- ztest suite passes on target or emulation, and the backend is named.
- Upload, physical, and runtime stages marked unverified unless separately evidenced.
- Human review for safety/security-relevant output.

## Acceptance
- Machine gates: checklist green; validation script passes.
- Human gate: reviewer sign-off for release use.

## Validation Procedure
1. `python scripts/validate_skills.py --skill axiom-framework-zephyr`.
2. Review checklist gates in `checklists/review.yaml`.
3. `west manifest --resolve` and confirm the versions in the build record.
4. Run a pristine `west build` for the exact board qualifier.
5. Inspect `.config`, `zephyr.dts`, generated header, and `rom_report`.
6. Run `west flash` and ztest only when execution is authorized; record evidence.
7. Human review for high-risk levels.

## Common Failure Modes
- Overlay not applied -> check the resolved `zephyr.dts` and board qualifier, not the overlay alone.
- Kconfig symbol silently dropped -> unmet dependency; read the warning and the generated `.config`.
- Stale build directory -> a different board or overlay set reused the CMake cache; rebuild pristine in a new directory.
- Board revision or variant mismatch -> build the exact qualifier and compare generated files.
- Module not discovered -> check the manifest entry and `west build -t list_modules`.
- Missing alias or disabled node -> fix the devicetree; do not add a C fallback pin.
- Sensor fetch error -> check bus, power, and pinctrl order; fetch before get.
- Workqueue starvation -> move blocking work to a dedicated queue.
- Thread stack overflow -> increase stack or reduce usage; record high-water mark.
- Power management breaks peripherals -> test wake, state retention, and residency.
- API compile error after upgrade -> compare headers and migration notes for the exact version span.
- Manifest and SDK disagree -> align both axes before writing code.

## Guardrails
- No secrets in files; no unsafe shell; no unvalidated paths; no network calls.
- Never claim certification or compliance from heuristic checks.
- Do not modify the core Zephyr tree; keep changes in the application or a module.
- Generated artifacts are evidence only when tied to an exact revision.

## Devicetree

The devicetree is the hardware contract; the resolved tree is the only evidence that a change was applied.

- Ground truth: `build/zephyr/zephyr.dts` (final resolved tree after all overlays) and `build/zephyr/include/generated/zephyr/devicetree_generated.h` (macros consumed by C). A source overlay that looks correct but does not appear in these files was not applied.
- Read before writing: start from the board's base `.dts` and existing overlays; reference nodes by label (`&uart0`), not by path.
- Variants: use `/delete-property/` for properties that must disappear (for example a regulator enable flag) and `/delete-node/` when hardware exists but must not be described or must be redefined. Re-declare the label afterwards if code still references it.
- Failure order when a peripheral does not work: (1) node status is `okay`; (2) `compatible` matches a binding; (3) pinctrl states are assigned (`pinctrl-0`, `pinctrl-names`); (4) `chosen` links the right node (console, shell UART); (5) aliases resolve; (6) clocks and interrupts appear in the resolved tree.
- Memory impact: run `west build -t rom_report` (and `ram_report`) after every non-trivial change and explain the delta.
- Checklist: overlay present in `zephyr.dts`; expected macros in the generated header; no orphan aliases; ROM/RAM delta recorded.
- Do not edit the Zephyr tree or the board's base files for application needs; overlays belong to the application or a module.

## Kconfig

- The generated `build/zephyr/.config` is the only proof that a symbol is enabled. Verify after every change (`grep CONFIG_X build/zephyr/.config`) instead of trusting `prj.conf` alone.
- Never force-select a symbol to silence a warning. If a dependency is unmet, enable the dependency or drop the feature; assigning `CONFIG_X=y` or adding `select` when dependencies are unmet silently drops the symbol.
- A warning of the form "attempt to assign to symbol X but it has unmet dependencies" means the symbol was NOT enabled; treat it as a failure, not noise.
- No `CONFIG_` prefix inside `.conf` files; the build system adds it.
- Prefer fragments for reusable configuration; document every non-default option; audit hidden dependencies with menuconfig search (`/`) and help (`?`).
- Keep a `.config` diff between candidate builds when debugging a regression.

## West Workspace, Build and Flash

Workspace lifecycle:

- `west init -m <manifest-repo> <dir>`, `west update`, `west topdir`, `west manifest --path`.
- `west manifest --resolve` prints the combined manifest after all imports; read it before assuming which revision a dependency actually has.
- `west manifest --freeze` locks every project to its current commit for a reproducible baseline. Keep the working manifest on tags; treat the frozen file as baseline evidence, not the daily file.
- `name-allowlist` under an imported project limits which modules are cloned. Do not guess the list: build once, list the module directories that produced output under `build/modules/`, add only those, then rebuild. Fewer checkouts mean a smaller audit surface and faster updates.
- `import: true` means the imported project's manifest owns the compatible Zephyr revision. Do not pin the same dependency twice; if both are pinned, record why.
- Tagged revisions are documented and debuggable; commit hashes are opaque. Pin tags in the working manifest and explain any hash pin.
- SDK and Zephyr versions form a two-axis matrix: record both, read migration notes for the span, upgrade both together, then rebuild pristine and compare `.config`, `zephyr.dts`, and memory reports.

Build and flash:

- Build out of source into a disposable directory: `west build -b <board>[/<soc>[/<variant>]] <app> -d <dir> --pristine=auto`.
- Never repopulate a build directory configured for a different board, SoC, shield, or overlay set; the CMake cache keeps stale values. Use a new directory.
- Retain with the exact revision: ELF, `.map`, `zephyr.dts`, `.config`, and the first failing compiler/linker command.
- `west build -t menuconfig` edits generated configuration; write accepted changes back to `prj.conf` or the overlay and re-verify with a pristine build.
- `west flash` and `west debug` are physical operations: inspect `west flash --context`, the runner, probe, serial port, target voltage, and reset behavior before use. A compile proves neither upload nor hardware behavior.
- Confirm board targets with `west boards`; a board family name or an old alias is not a verified target.

## Drivers and IO

- Use `gpio_dt_spec` from devicetree (`GPIO_DT_SPEC_GET`, `GPIO_DT_SPEC_GET_BY_IDX`, `DT_ALIAS`) and the `_dt` GPIO API variants. Never hardcode port/pin numbers; the spec also carries polarity.
- Check `device_is_ready()` before use and return a negative errno on failure.
- Sensor reads are two steps: `sensor_sample_fetch()` once, then `sensor_channel_get()` per channel. Check both return values; fetch may block on the bus.
- Sample sensors from a dedicated work queue (`k_work_delayable` on a custom queue), never the system queue for blocking work and never an ISR. Publish the latest value through a lock or an atomic snapshot, and document whether consumers need latest-value or lossless ordering.
- Keep pin states in a shared `.dtsi` (`<board>_pins.dtsi`) so board revisions cannot disagree; give each peripheral its named pinctrl states.
- Alias lint: every `DT_ALIAS(x)` used in code must exist and be `okay` in the resolved tree; every alias in the overlay should be used or removed.
- Prefer devicetree instances over `device_get_binding()`; instance lookup is compile-time checked.

## Workqueues

- System workqueue for short, non-blocking work only.
- Dedicated workqueue for blocking or long work; never block the system queue.
- Defer heavy work out of ISRs; use `k_work_submit` and `k_work_schedule`.
- Document ownership, lifetime, and cancellation of every work item.

## Threads

- Declare priority, stack size, and entry point; prefer static definitions (`K_THREAD_DEFINE`) for core threads.
- Use mutexes and semaphores; enable priority inheritance where inversion is possible.
- Measure stack high-water marks under real load and record them in the thread table.
- Justify each priority relative to workqueue and ISR priorities.

## Power Management

- Enable the PM subsystem, configure states, and respect minimum residency: entering a state for less than its minimum residency costs more than it saves.
- Test sleep and wake with each peripheral; measure current and wake latency.
- Document the power budget and margins.

## Logging

- Use LOG_MODULE_REGISTER and levels.
- Gate verbose logs behind configuration.
- Avoid logging secrets.
- Capture logs for evidence.

## Shell

- Enable shell for interactive debugging.
- Register commands with clear help text.
- Gate shell in production builds.
- Avoid exposing unsafe commands.

## Testing (ztest)

- Write unit and integration tests with ztest.
- Use twister to run the matrix; keep the JSON artifact with the revision.
- Run on target or native_sim, and name the backend in the result.
- Emulation results do not certify target behavior.

## Portability Across Boards

- Keep board-specific code in overlays and Kconfig, not in preprocessor branches inside drivers.
- Share pin states through a common `.dtsi`; lint aliases against the resolved tree.
- Test on at least two board qualifiers when feasible.
- Avoid hardcoded pins or addresses.
- Document supported board qualifiers and revisions.

## Board Definitions (HWMv2)

- Hardware Model v2 composes the board name as `<board>/<soc>[/<variant>]`; revisions are declared separately in `board.yml`. Record the full qualifier and revision in every build command and report.
- `board.yml` owns identity: board name, vendor, SoC list, revision format/default/list, variants.
- Share definitions in `<board>_common.dtsi`; keep revision differences in revision overlays and config fragments, variant differences in variant files. The base `.dts` stays minimal.
- A port is complete only when every claimed revision/variant builds a hello-world application and the generated files show the expected differences.
- Include `Kconfig.board`, `<board>_defconfig`, `CMakeLists.txt`, base `.dts`, pinctrl states, and flash partitions.
- Keep custom board files in a separate module or directory, not in the Zephyr tree.

## Out-of-tree Modules

- A module is identified by `zephyr/module.yml` declaring `build.cmake` and `build.kconfig` paths.
- Discovery comes from the manifest entry (or `ZEPHYR_MODULES`), not from copying sources into the Zephyr tree. `west build -t list_modules` proves discovery.
- Glue pattern: keep third-party sources untouched; put Zephyr-specific CMake in `zephyr/CMakeLists.txt` with `zephyr_library()`, `zephyr_library_sources()`, and `zephyr_include_directories()`.
- Guard the module CMake with the module's own Kconfig symbol so a disabled module compiles nothing.
- Pin the module revision in the manifest like any other dependency and record it with the build.

## Version-aware API Guidance

- Before emitting API code, resolve the exact Zephyr and SDK versions from the workspace manifest. Name the version the code is valid for.
- Add inline notes ("as of Zephyr X.Y, ...") and name the replacement when an API was renamed, moved, or removed.
- Classify platform fit honestly: native support, experimental support, or no native support. For non-native targets, list escape hatches in order with their production caveats; recommending migration to a supported platform is a legitimate answer for a new project.
- A sample from another release is not proof; compile against this workspace's headers and generated configuration.

## Verification Ladder

Each claim stops at the strongest stage actually performed:

1. Static: manifest, `.config`, `zephyr.dts`, generated header, code review.
2. Build: pristine build, warnings reviewed, artifact retained.
3. Memory: `rom_report`/`ram_report` against budget, stated as fits-with-margin, at-budget, over-budget, or unresolved. Never a bare "fits".
4. Upload/physical/runtime: unverified until a log, measurement, photo, or trace exists; flashing and debugging can alter hardware.

## Hardware-Aware Notes

- Board selection: match SoC, flash, RAM, and peripherals.
- Pin constraints: respect reserved pins and strapping.
- External components: verify voltage and bus compatibility.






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


## References
- Zephyr documentation (landing: https://docs.zephyrproject.org/latest/).
- Zephyr west documentation (landing: https://docs.zephyrproject.org/latest/develop/west/index.html).
- Zephyr testing documentation (landing: https://docs.zephyrproject.org/latest/develop/test/index.html).