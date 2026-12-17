# .mpy compatibility and heap fragmentation

## .mpy ABI factors

A .mpy file is valid only for the MicroPython ABI that produced it:

- mpy version and sub-version.
- Bytecode flags.
- Small integer configuration.

Read the version from the device (`sys.implementation.mpy`) and use a
matching mpy-cross. Never ship .mpy from another firmware release. When in
doubt, freeze the source or deploy plain .py.

## Frozen versus filesystem

- Freeze stable libraries and hot code into firmware.
- Keep configuration, certificates, and updatable application code on the
  filesystem.
- A frozen module cannot be patched without reflashing.
- After deploy, confirm which object was imported and from where
  (`__file__`, `module.__dict__`).

## Heap and fragmentation

- Record `gc.mem_free()`, `gc.mem_alloc()`, and port heap details at boot,
  after init, and at steady state.
- Mark-sweep GC does not compact: mixed allocation sizes leave unusable gaps.
- A monotonic decline in free heap is a leak; a sawtooth with a falling floor
  is fragmentation.
- Reduce temporary strings, large transient buffers, dynamic imports, and
  per-iteration objects; prefer preallocated `bytearray`, `memoryview`, and
  fixed pools.
- Measure before optimizing; fragmentation is diagnosed from traces, not
  intuition.
