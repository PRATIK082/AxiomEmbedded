# Emulator Fidelity Matrix

- target: sensor-node rev C
- simulator: renode 1.15.3
- run_date: 2026-03-06
- source_revision: git abc1234

## Project Files

| file | role | revision | sha256 | owner |
|---|---|---|---|---|
| boards/target.repl | platform model: CPU, memories, peripherals, IRQ topology | model-2026.1 | 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef | model-team |
| tests/boot.resc | script: machine, platform, image, analyzers, terminals | rev 12 | 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef | firmware-team |
| tests/boot.robot | suite: checks, stimulus, assertions, setup and teardown | rev 12 | 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef | test-team |
| build/firmware.elf | firmware image from the source revision and toolchain | abc1234 | 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef | firmware-team |

## Claims

| id | claim | mechanism | class | evidence |
|---|---|---|---|---|
| C-001 | UART TX completes an interrupt-driven transfer | uart peripheral with IRQ | SUPPORTED | model implements uart and irq; test asserts received bytes |
| C-002 | Watchdog resets the core after a 2 s timeout | watchdog timing | APPROXIMATE | idealization: virtual time, no oscillator drift or reset delay |
| C-003 | Brownout detector trips below 2.9 V | analog supply comparator | MISSING | no model; route to hardware only |
| C-004 | DMA cancels a transfer on error | dma error path | UNVERIFIED | model exists; fidelity provisional until cross-checked |

- Test coverage and model coverage are tracked separately; a passing test never upgrades a class.

## CI Recipe

- simulator_version: 1.15.3
- simulator_sha256: 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
- command: renode-test --variable PLATFORM:boards/target.repl --variable IMAGE:build/firmware.elf tests/boot.robot
- determinism: virtual time, network disabled, fixed test order, seed 0
- artifacts: robot_output.xml, console.log, uart.log, run_manifest.json
- fail_on: nonzero exit, any fail, hash mismatch, missing artifact
- retries: 0

## Model Issues

| claim | symptom | issue_ref | workaround | status | removal_condition |
|---|---|---|---|---|---|
| C-002 | watchdog fires at a different virtual time than hardware | upstream-1234 | assertion widened to a range, DEV-07 | open | fixed simulator version verified against a hardware trace |
| C-004 | DMA cancel path not cross-checked | local-44 | none | quarantined | hardware trace captured |

## Verdict

- verdict: PASS-WITH-LIMITS
- claim_count: 4
- release_use: C-001 only; C-002 with the idealization stated; C-003 and C-004 are not release inputs
