# Embedded debugging MCP tools

AxiomEmbedded adds four original, read-only MCP tools and matching CLI
subcommands under `axiom debug`. They implement the planning, discovery,
evidence and preview layers of the `debugging` skill and the
`axiom-debugging-wizard` routing workflow.

| MCP tool | CLI mirror | Purpose | Safety |
|---|---|---|---|
| `debug_plan` | `axiom debug plan` | Route a request to subgroups, playbooks, required inputs and next actions; refuse boundary requests | Read-only, deterministic |
| `debug_tool_matrix` | `axiom debug tools` | Discover compilers, probes, observers and simulators by category | Read-only PATH/version discovery |
| `debug_fault_decode` | `axiom debug decode-fault` | Decode Armv7-M CFSR/HFSR/SHCSR snapshots into evidence bits, warnings and next checks | Evidence only; never claims root cause |
| `debug_session_preview` | `axiom debug session-preview` | Build dry-run argv plans for OpenOCD, J-Link, probe-rs or GDB | Never executes; mutating actions require confirmation |

## Boundary and approval model

- `debug_plan` returns `request_type: boundary`, no subgroups and a
  `boundary_notice` for requests to bypass safety or security controls,
  extract production keys, or operate on unauthorized targets.
- `debug_tool_matrix` only calls the existing toolchain detector and never
  installs or runs a target operation.
- `debug_fault_decode` reports register bit facts such as `PRECISERR`,
  `BFARVALID`, `FORCED` or stack faults with evidence hints. A decoded bit is
  not a root cause: correlate the snapshot with stacked PC/LR, the matching
  ELF, build hash and recent changes.
- `debug_session_preview` emits argv-style command previews plus
  preconditions, stop conditions and expected evidence. It always returns
  `executed: false`. Actions that change target state (`halt`, `run`, `reset`,
  `step`, `write_memory`, breakpoints, `flash`, `rtt_write`) return
  `approval-required` until `confirm_mutating` is true. Actual execution stays
  with approved repository commands and human review.
- Repository-relative firmware and ELF paths are required; absolute paths,
  parent traversal and shell control characters are rejected.

## Example calls

```json
{"method": "tools/call", "params": {"name": "debug_plan", "arguments": {"request": "hardfault after watchdog reset", "target": "STM32F407VG"}}}
```

```json
{"method": "tools/call", "params": {"name": "debug_fault_decode", "arguments": {"snapshot": {"CFSR": "0x00008200", "BFAR": "0x40021000"}}}}
```

```json
{"method": "tools/call", "params": {"name": "debug_session_preview", "arguments": {"target": "STM32F407VG", "backend": "probe-rs", "actions": ["inspect_registers", "read_memory"], "address": "0x20000000", "size": 16}}}
```

## Agent integration

`agents/debugging` uses these tools in a fixed loop:

1. `debug_plan` intake and boundary check.
2. `debug_tool_matrix` read-only environment discovery.
3. Load `debugging` for canonical subgroup matrices and playbooks.
4. `debug_fault_decode` for fault evidence.
5. `debug_session_preview` before any target action; human approval for
   mutating actions.
6. Approved build, probe or flash execution with before/after evidence.
7. Minimal fix, regression check, prevention action and reviewer sign-off.

## Tests

- `tests/test_debugger.py` covers request routing, boundary refusal, fault bit
  decoding, warnings, tool discovery and session preview validation.
- `tests/test_debug_mcp.py` covers MCP schemas, dispatch, confirmation gates,
  CLI parity and boundary handling.

This document is original AxiomEmbedded content.
