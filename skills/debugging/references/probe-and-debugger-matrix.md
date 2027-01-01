# Probe and Debugger Matrix

This reference is original AxiomEmbedded guidance for subgroup SG-PROBE.
Confirm target voltage, interface, reset policy and lifecycle state before
connecting. If debug access is locked, stop and report the protection state.

## Probe and tool selection

| Tool | Discovery | Typical actions | Evidence and cautions |
|---|---|---|---|
| J-Link | probe list/info, interface speed | flash, erase check, reset, halt/go, registers, memory, RTT, SWO, GDB | save probe info and command log; confirm target voltage |
| OpenOCD | adapter/target/board config scan | probe, target list, flash banks, reset, halt/step, GDB server, semihosting, ITM/SWO | save config and server log; config mismatch is common |
| probe-rs | probe list, target info | flash, reset, read/write memory, attach/run, RTT, GDB | record probe firmware and chip support |
| GDB/LLDB | remote target connect | breakpoints, watchpoints, backtrace, registers, memory | ensure ELF symbols and correct optimization level |
| pyOCD | probe scan | flash, reset, GDB server, SWO | record CMSIS-pack version |
| ST-Link/CMSIS-DAP/DAPLink | probe scan | flash, reset, SWD/JTAG bridge | check firmware version and wiring |
| Keil/IAR/TRACE32 debugger | target configuration | breakpoints, trace, memory, timing | export trace and settings with the report |

## Connection checklist

- Confirm target, adapter, interface (SWD/JTAG), speed and impedance.
- Verify board power source, target reference voltage and common ground.
- Use connect-under-reset when firmware disables debug pins or enters low
  power before the probe attaches.
- Check access port and core selection on multicore SoCs; record core ID.
- Protect flash write/erase with explicit authorization and image hash.
- Keep a recovery path (boot mode, serial loader, known-good image).

## Register and memory work

- Read reset reason, fault status, boot mode and watchdog registers first;
  preserve them before clearing.
- Use watchpoints for corruption where supported; otherwise place checks
  around suspect writes with minimal timing impact.
- Distinguish cached/shadowed memory, DMA-visible regions and security
  protected regions when reading memory.
- Never overwrite calibration, identity or production key regions.

## Trace and debug channel choice

| Channel | Best for | Limits |
|---|---|---|
| UART serial console | boot log, diagnostics, simple commands | low bandwidth, framing/clock risks |
| semihosting | early bring-up and assertions | halts core; changes timing |
| RTT | low-overhead printf and binary streams | requires RAM buffer and debug connection |
| SWO/ITM | instrumentation and some timestamps | pin/clock configuration required |
| ETM trace | instruction flow and timing root cause | high bandwidth, buffer setup required |
| GDB/LLDB | breakpoints, stepping, symbols | invasive on timing-sensitive faults |
| Logic analyzer | physical timing and bus-level correlation | limited protocol state |

## Locked or failing attach

1. Verify wiring, ground, target voltage and reset.
2. Try lower interface speed and connect-under-reset.
3. Check device lifecycle/readout protection and debug authentication.
4. Check SoC errata, power sequencing and watchdog reset loop.
5. Record denial evidence and escalate rather than attempting a bypass.
