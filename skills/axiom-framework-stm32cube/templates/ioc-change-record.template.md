# .ioc change record -- <part> <feature>

Artifact type: clock configuration record
Date: <ISO8601>
Author: <name or role>

## .ioc Change

- Exact part: <order code>, package <...>, flash/RAM <...>, silicon revision <...>
- CubeMX version: <...>; firmware package: <...>; compiler: <...>
- .ioc device family, name, package: <...>
- Intent: <pins, modes, clock source, IRQ priorities, DMA requests>
- .ioc hash before and after: <sha256, sha256>
- Change method: <GUI or deliberate text edit>

## Generated Diff

```text
<diff summary: files changed, hunks, and why each is intended>
```

- USER CODE blocks preserved: <yes/no, evidence>
- Unrelated churn rejected: <renamed files, reordered includes, changed defaults>
- Durable logic moved to owned modules: <paths>

## Clock Budget

| Node | Source | Configured | Maximum | Margin | Method |
|---|---|---|---|---|---|
| HSE_VALUE | crystal | <MHz> | <MHz> | <...> | <schematic> |
| PLL input | <...> | <MHz> | <MHz> | <...> | <datasheet> |
| PLL VCO | <...> | <MHz> | <MHz> | <...> | <datasheet> |
| SYSCLK / HCLK | <...> | <MHz> | <MHz> | <...> | <readback> |
| PCLK1 / PCLK2 | <...> | <MHz> | <MHz> | <...> | <readback> |
| Flash latency | <wait states> | <ws> | <ws> | <...> | <manual> |
| USB / RNG / SDMMC / ADC | <...> | <MHz> | <MHz> | <...> | <manual> |

- Timer kernel clock doubling rule applied: <yes/no>
- RTC and watchdog sources: <...>
- Clock failure path reviewed: <HSE timeout, Error_Handler>

## Priority Budget

- `__NVIC_PRIO_BITS`: <n>, confirmed against the reference manual.
- Priority grouping: <...>
- RTOS max-syscall priority: <n>, or no RTOS.

| IRQ | Priority | Group | Calls kernel API | Rationale |
|---|---|---|---|---|
| <name> | <n> | <...> | <yes/no> | <...> |

## DMA and Cache

| Stream/channel | Peripheral | Direction | Width | Alignment | Buffer lifetime | IRQ priority |
|---|---|---|---|---|---|---|
| <n> | <...> | <...> | <...> | <...> | <...> | <n> |

- Cache policy: <non-cacheable MPU region or explicit maintenance>
- Maintenance operations: clean before transmit, invalidate before receive,
  never a line holding unrelated variables.
- DMA-reachable memory verified: <...>
- Error and half-transfer callbacks: <...>

## Startup and Linker

- Vector table address and VTOR: <...>
- Bootloader application offset: <...>
- Stack and heap size and rationale: <...>
- Sections: fast RAM, CCM, no-init: <...>
- MPU regions: <...>
- Reset handler chain: <...>

## Part Identity

- Device ID and revision read back at runtime: <value, register>
- Unique ID: <value, register>
- Option bytes / boot configuration: <...>
- Errata reviewed for enabled peripherals: <list>

## Bring-Up Evidence

- Clean rebuild diff against the committed tree: <finding>
- Runtime SystemCoreClock and peripheral clocks: <values>
- Interrupt preemption test per priority group: <result>
- DMA loopback with cache enabled: <iterations, result>
- Deliberate HardFault and stack analysis: <result>
- Map-file findings: <...>
