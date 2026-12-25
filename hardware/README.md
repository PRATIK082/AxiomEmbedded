# Hardware model

Represent hardware as structured project artifacts under one model
(`schema.yaml`):

- Board identity and registry: `hardware/boards/*.yaml`, one profile per
  exact identity tuple (part, board revision, module suffix, memory
  population), with a source per field and an unverified-by-default physical
  status. The index is derived from the profiles, never hand-maintained.
- Pin, rail and power ownership: pin disclaimers, voltage domains, rail and
  current budgets live in the board profile.
- Bench profile: `board_config.yaml` (owned by axiom-hw-interface-control) is
  one profile of the same model. It references a board profile id and holds
  the only physical instrument addresses; it never redefines a rail limit or
  a pin owner.
- Mechanical and deployment constraints: envelope, thermal limits, BOM
  references and deployment data are profile sections.

## Platform overlays

Vendor SDK and runtime constraints (STM32Cube, Pico SDK, MicroPython) are
deliberately not `platforms/` entries. Platforms model compute classes and
OS/RTOS classes; adding vendor ids would pollute `engage` matching without
behavior behind them. Vendor constraints live in the framework skills and
their toolchain detectors, while architecture facts (RP2040 Cortex-M0+,
RP2350 Cortex-M33/RISC-V, STM32 families) stay in `processor` of the board
profile.

## Sources and limits

A registry match is a documentary conclusion, never a physical verification.
Every identity field needs a source; missing evidence is an open question,
never a default.
