# Bring-up record -- <board> <firmware>

Artifact type: bring-up report
Date: <ISO8601>
Author: <name or role>

## Build Record

- Chip and silicon revision: <RP2040 | RP2350, rev>
- Board: <official board name or custom board design>
- Board header: <path, or SDK default and why>
- Pico SDK: <release tag or commit>, PICO_SDK_PATH <path>
- Toolchain: arm-none-eabi-gcc <version>, CMake <version>, Ninja <version>
- Configure command:
  `cmake -S . -B build -G Ninja -DPICO_BOARD=<board> -DPICO_PLATFORM=<rp2040|rp2350>`
- Resolved cache values: PICO_BOARD, PICO_PLATFORM, PICO_FLASH_SIZE_BYTES,
  PICO_DEFAULT_LED_PIN, PICO_STDIO_*, PICO_BINARY_TYPE
- Linked SDK libraries: <list>

## Clock Budget

| Clock | Source | Nominal | Maximum | Margin | Method |
|---|---|---|---|---|---|
| System | <crystal, PLL> | <MHz> | <MHz> | <MHz> | <readback> |
| Peripheral | <...> | <MHz> | <MHz> | <MHz> | <...> |
| USB | <...> | 48 MHz | 48 MHz | 0 | <...> |
| ADC | <...> | <MHz> | <MHz> | <MHz> | <...> |
| Watchdog | <...> | <Hz> | <...> | <...> | <...> |

## Pin Ownership

| Pin | Owner | Function | Alternate | Pull | Drive | Schematic ref |
|---|---|---|---|---|---|---|
| <GPIO> | <owner> | <function> | <...> | <...> | <...> | <sheet> |

## PIO Review

| Program | Block | SM | GPIO range | Divider | Timing | Wrap | Side-set | FIFO join | Autopush/pull | Shift dir | IRQ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| <name> | <n> | <n> | <range> | <value> | <ns per step> | <target> | <bits, delays> | <tx/rx> | <thresholds> | <left/right> | <flags> |

- Timing budget checked at the real system clock: <...>
- Hardware peripheral alternative rejected because: <...>

## DMA Review

| Channel | Pacing | DREQ | Width | Increment | Ring/chain | IRQ | Buffer lifetime |
|---|---|---|---|---|---|---|---|
| <n> | <...> | <...> | <...> | <...> | <...> | <...> | <...> |

## Multicore Ownership

| Resource | Owner core | Mechanism |
|---|---|---|
| Boot, stdio, USB | core 0 | <...> |
| <peripheral> | <core> | <mutex, queue, FIFO> |
| Shared buffer <name> | <core> | <documented protocol> |

- Core 1 launch: `multicore_launch_core1`, reserved stack <bytes> from the map.
- Lock discipline: no unbounded spin; stdio guarded.

## Boot and Flash

- Boot stage: <stage2 variant>
- Flash size and partition map: <...>
- Flash write procedure: run from RAM, interrupts and XIP disabled, other
  core locked out.
- Power-loss recovery path: <...>

## Bring-Up Evidence

- ELF: <path, sha256>, size section summary, stack/heap symbols
- UF2: <path, sha256>, packaged from the ELF above
- `picotool info -a`: <part id, flash size, boot type, binary info>
- BOOTSEL recovery: <procedure, verified on date>
- Pin toggles, PIO capture, DMA integrity, multicore stress, watchdog reset:
  <results>
