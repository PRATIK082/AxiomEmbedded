# Debugging Wizard Overview

This skill is original AxiomEmbedded content. It is the entry and routing
workflow for embedded debugging and delegates detailed procedures to the
canonical `debugging` skill.

## Routing summary

| User intent | Route | Canonical reference in `debugging` |
|---|---|---|
| reproduce a failure | SG-OBSERVE + SG-PROBE | request-router.md, observation-and-bus-tools.md |
| diagnose fault/reset/hang | SG-PROBE + SG-OBSERVE + SG-FIX | fault-playbooks.md, probe-and-debugger-matrix.md |
| repair build/link/size | SG-BUILD + SG-FIX | toolchain-matrix.md |
| observe serial/CAN/Ethernet | SG-OBSERVE | observation-and-bus-tools.md |
| fix, patch or root cause | SG-BUILD/PROBE/OBSERVE/FIX | fault-playbooks.md |
| update/migrate SDK/toolchain | SG-BUILD + SG-FIX | toolchain-matrix.md, fault-playbooks.md |
| verify/regression | SG-OBSERVE + SG-FIX | fault-playbooks.md |
| report evidence | SG-FIX | templates/artifact.template.md in debugging |

## Routing flow

1. Normalize request and detect unsafe/unauthorized boundary.
2. Identify objective, repository/project, target and tool context.
3. Ask for missing critical inputs or use read-only discovery.
4. Select subgroups and playbooks; optionally run
   `skills/debugging/scripts/route_debug_request.py`.
5. Record Evidence Plan and Fix or Update Plan.
6. Execute canonical `debugging` methods, capture evidence and verify.
7. Validate both artifacts and collect reviewer sign-off.

## Example

Request: "Fix HardFault after watchdog reset on our STM32 board."

Route: request type diagnose; subgroups SG-PROBE, SG-OBSERVE, SG-FIX;
playbooks fault and reset; required inputs repository path, board/probe
context, authorized scope and reset/fault evidence. Ask for missing board/probe
or project details; read reset cause and fault registers before source edits;
then delegate to `debugging` playbooks and produce validated artifacts.

## Standards and artifacts

- Standards identifiers: IEEE 1044 (anomaly taxonomy), Arm CoreSight (trace
  architecture). No normative text is reproduced.
- Artifacts: routing plan/report and run manifest; canonical debugging record
  and optional patch/tests.
- Related skill: `debugging` (canonical standard).
