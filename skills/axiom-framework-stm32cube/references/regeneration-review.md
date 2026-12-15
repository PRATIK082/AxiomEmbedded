# Regeneration review

## .ioc ownership

- Treat the .ioc as source: commit it, review it, and never let a local
  regeneration drift from the repository.
- If the .ioc is missing, stop and recover it from a known-good build before
  editing generated code.
- Write the intent first, then change the .ioc, then inspect the raw diff
  before generating.

## Generated diff review

- Generated files change only where the .ioc changed.
- Reject unrelated churn: renamed files, reordered includes, changed
  defaults, dropped USER CODE.
- Hand-written logic lives between matching USER CODE markers, or better in
  separate application files the generator never touches.

## Clock checks against the reference manual

- Oscillator source and HSE_VALUE match the physical crystal.
- PLL input, VCO, and output ranges are legal for the part.
- Every bus is at or below its maximum at the chosen voltage scale.
- Flash wait states match HCLK and voltage scaling.
- Timer kernel clocks account for the APB prescaler doubling rule.
- USB, RNG, SDMMC, and ADC kernel clocks meet their exact requirements.
- RTC and watchdog clock sources are intentionally chosen.

## Priority checks

- Read the implemented priority bits (`__NVIC_PRIO_BITS`) from the device
  header; never assume four.
- Decide priority grouping once and assign every ISR a priority.
- With an RTOS, ISRs that call kernel APIs are at or below the max-syscall
  priority.

## Cache and DMA

- DMA buffers are cache-line aligned.
- Either place them in a non-cacheable MPU region or maintain the cache
  explicitly: clean before transmit, invalidate before receive.
- Never invalidate a line that holds unrelated variables.
- Check that the DMA can reach the chosen memory region.
