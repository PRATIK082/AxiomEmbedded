# Tool Install, Prerequisites and Safety

Original AxiomEmbedded guidance for preparing the debugging environment. Tool
names below are ecosystem identifiers; install the exact versions your project
requires and record them in the debug record.

## Core tool families and prerequisites

| Capability | Typical tools | Prerequisites to verify |
|---|---|---|
| C/C++ build | CMake, Ninja, Make, GCC/Clang, Keil MDK, IAR, EIDE, SDK tools | exact compiler/linker versions, license/setup where applicable |
| Binary inspection | readelf, nm, objdump, objcopy, size, fromelf | ELF and map match the flashed image |
| Probe and debug | J-Link, OpenOCD, probe-rs, GDB, LLDB, pyOCD | probe firmware/driver, USB permissions, target config |
| Serial and terminal | serial terminal, pyserial, SSH client | correct port, baud, voltage/level, authorized session |
| Trace and logic | RTT/SWO/ITM/ETM tools, sigrok, logic analyzer | pin/clock setup, buffer size, overflow handling |
| Bus and network | SocketCAN/can-utils, python-can, DBC decoder, tshark | interface mapping, termination, capture bounds |
| Embedded Rust | Cargo, probe-rs, cargo-embed | target triple, linker config, probe permissions |

## Tool discovery gate

Before running build, flash, debug or capture:

1. Confirm the command exists and report its version.
2. Confirm the exact project file and target/preset/board.
3. Confirm the probe, interface and port are present and authorized.
4. Confirm the artifact or image hash to be flashed or observed.
5. If anything is ambiguous or missing, stop and ask; never guess.

## Environment hygiene

- Record operating system, user permissions, USB/serial ports and environment
  variables affecting the toolchain.
- Use virtual environments or pinned tool versions where possible.
- Preserve raw logs before transforming them; store hashes in the run manifest.
- Avoid spaces and non-ASCII characters in paths for embedded toolchains.

## Bench safety

- Keep work on an ESD-safe bench; use current-limited power supplies.
- Verify voltage levels before connecting probes, adapters and serial devices.
- Do not hot-plug probes on powered targets.
- Keep high-speed traces and long leads controlled; check grounding.
- For RF, high voltage, automotive or medical targets use the approved
  isolation/shielded setup and authorized rules of engagement.
- Stop immediately on heating, smell, unstable supply, safety interlock or
  unexpected target resets caused by measurement.

## Data and security boundaries

- Redact credentials, keys, serial numbers and personal data from shared logs.
- Do not bypass readout protection, debug lifecycle locks or security controls.
- Do not flash production devices or unapproved images.
- Keep extracted binaries and captures inside the authorized evidence store.

## Minimum validation

- Tool versions and discovery output recorded.
- Commands are re-runnable from the debug record or manifest.
- No secrets or raw customer data in the report.
- Any missing prerequisite is reported as a blocker, not worked around silently.
