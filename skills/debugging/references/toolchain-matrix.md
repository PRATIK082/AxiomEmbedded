# Toolchain and Compiler Matrix

This reference is original AxiomEmbedded guidance for subgroup SG-BUILD.
Discover exact project files, presets, targets and tool versions before
running a build; never guess among multiple projects or configurations.

## Project discovery

| Project marker | Ecosystem | Discovery commands | Ambiguity rule |
|---|---|---|---|
| CMakeLists.txt, CMakePresets.json | CMake | list presets; list targets; inspect toolchain file | require explicit preset when multiple |
| Makefile, *.mk | Make | inspect default goal, cross prefix and variables | require goal and toolchain prefix |
| *.uvprojx, *.uvproj, *.uvmpw | Keil MDK | list projects, targets and packs | require project and target |
| .eide/eide.yml | EIDE | list configurations and toolchain path | require configuration |
| *.ewp, *.eww | IAR | list configurations and output format | require configuration |
| Cargo.toml, .cargo/config.toml | Rust | list target and probe settings | require target triple |
| platformio.ini | PlatformIO | list environments and board | require environment |
| sdkconfig, west.yml, *.ioc, nRF/GUI/TI project files | Vendor SDK | identify SDK version and board | require board and SDK config |

## Compiler and build rules

| Toolchain | Common build entry | Artifact checks | Notes |
|---|---|---|---|
| arm-none-eabi-gcc + CMake/Ninja | configure preset; build; size | ELF, map, BIN/HEX, section sizes | keep -g3 map for field images |
| Keil MDK (armclang/armcc) | UV4 build/rebuild/clean; fromelf | AXF, HEX, map, scatter file | check pack and device target |
| EIDE | build/rebuild/clean/size | ELF/HEX/BIN and builder log | verify toolchain path |
| IAR (iccarm/ilinkarm) | build/rebuild | OUT, HEX, map | check config and optimization |
| Clang/LLVM + lld | build; objcopy | ELF, map, HEX | confirm target triple and linker script |
| ESP-IDF / Zephyr | idf.py or west build | ELF, map, partition/table | record SDK and board revision |
| STM32Cube / nRF / TI SDK | project build target | ELF/HEX, map | record IDE/SDK version |
| PlatformIO | run/build/clean/size | ELF/HEX and dependency lock | pin platform and packages |
| Rust embedded + probe-rs | cargo build; size | ELF and target config | confirm linker flags and memory.x |

## Debuggability flags

- Keep debug symbols: `-g3` or nearest toolchain equivalent.
- Prefer `-Og` (or `-O0`) for diagnosis; reproduce release faults by matching
  optimization level and using volatile/barrier instrumentation carefully.
- Add `-fno-omit-frame-pointer` and optional `-fstack-usage` where supported.
- Record every flag difference between failing and known-good builds.
- Do not disable warnings or hardening flags just to obtain a passing build.

## Artifact inspection

- `readelf -S` / `readelf -h`: entry point, sections, attributes and alignment.
- `nm -n`: symbol presence and address ordering; catch stripped or duplicate
  symbols before attaching a debugger.
- `objdump -d -S` / toolchain disassembler: faulting instruction context.
- `objcopy`: export exact BIN/HEX used for flashing; record its hash.
- `size` / map delta: compare flash and RAM growth before/after a change.
- Linker script: verify memory regions, stack/heap reservation, alignment,
  section placement and startup/vector table ownership.

## Build failure triage

1. Capture exact command line and first error, not the final cascade.
2. Check toolchain version, environment, include paths and generated files.
3. Check missing symbols, library order, weak/strong definitions, ABI/mismatched
   compiler libraries and stale objects.
4. For link overflow inspect the map and section sizes before changing code.
5. Clean rebuild after build-system edits; verify commands are reproducible.
