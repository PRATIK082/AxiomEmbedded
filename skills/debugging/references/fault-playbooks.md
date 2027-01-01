# Fault Playbooks

Original AxiomEmbedded playbooks for subgroup SG-FIX and diagnosis. Keep every
experiment bounded, save evidence before changing state, and stop when a stop
condition appears.

## HardFault, bus fault, usage fault or memory fault

1. Read fault status and stacked register frame; compute faulting address.
2. Locate instruction and source line with the matching ELF/map file.
3. Check vector table, stack pointer alignment, MPU/MMU config, null or
   dangling pointer, unaligned access and execution of invalid memory.
4. Capture reset sequence and reproduce under the same optimization level.
5. Stop conditions: missing ELF symbols, locked debug access, unknown memory
   corruption touching safety/security state.

## Watchdog reset, brownout or unexpected reset loop

1. Read reset cause, watchdog flags, brownout/POR flags before clearing them.
2. Measure rails and reset pin during the loop; correlate time with load.
3. Check watchdog window/service path, interrupt priorities, lockups, sleep
   state and boot software.
4. Stop conditions: unstable/overheating power hardware, unapproved power
   wiring changes.

## Boot hang or boot loop

1. Check boot pins, power-on sequencing, clocks and reset release.
2. Confirm image offset, entry point, CRC/signature, partition layout and
   vector table.
3. Capture earliest serial/trace output; determine last reached boot stage.
4. Stop conditions: locked secure lifecycle state, unauthorized erase/write.

## Stack or memory corruption

1. Compare map/stack usage and call depth on failing vs known-good builds.
2. Check array bounds, lifetimes, DMA buffers, ISR nesting and heap use.
3. Use canaries, MPU regions or access watchpoints to catch first corruption.
4. Stop conditions: instrumentation changes timing enough to hide fault, or
   corruption touches safety data without approval.

## Peripheral timeout or missed deadline

1. Verify clock enable, reset state, interrupt priority/enable and DMA config.
2. Read peripheral status, flags and error registers; capture register trace.
3. Check scheduling, priority inversion, blocking calls and tick source.
4. Stop conditions: measurement perturbs timing beyond stated bounds.

## CAN or CAN-FD bus-off and error frames

1. Check termination resistance (120 ohm at physical ends), wiring, stubs and
   ground; confirm bitrate and sample point.
2. Inspect error counters, bus state, error frames and controller register
   configuration; use a second analyzer for cross-check.
3. Capture raw frames with timestamps; decode with a versioned DBC afterward.
4. Stop conditions: live vehicle or unauthorized bus, missing termination that
   disturbs other nodes.

## UART serial garbage or framing errors

1. Confirm logic level, ground, baud, parity, stop bits, data bits and flow
   control; verify UART clock source accuracy.
2. Capture raw bytes with logic analyzer and check bit periods.
3. Check inversion, pin mapping, interrupt latency and overrun flags.
4. Stop conditions: unknown voltage on pins, unapproved safety interface.

## OTA or firmware update failure

1. Confirm baseline version, image hash, signature format and rollback path.
2. Check transport, chunking, erase range, offsets, power stability, version
   and anti-rollback policy; verify recovery path first.
3. Capture server and client logs with timestamps and retries.
4. Stop conditions: no recovery path, write/erase not authorized, production
   keys or devices in scope.

## Build or linker failure

1. Discover project, preset, target and exact compiler/linker version.
2. Capture full command line and first error; fix one root error at a time.
3. Inspect include paths, library order, ABI, map regions, entry/vector and
   generated files; avoid hand-editing generated output.
4. Stop conditions: ambiguous project/preset, build requires disabling safety
   checks or warnings to pass.

## General playbook

When no specific playbook matches: state the observable symptom, record the
environment and build hashes, select one discriminating experiment, and record
the result before the next attempt.
