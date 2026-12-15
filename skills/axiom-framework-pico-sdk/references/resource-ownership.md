# Resource ownership -- PIO, DMA, multicore

## PIO state machine record

- Program name and source.
- Block and SM index.
- Claimed GPIO range.
- Clock divider and resulting timing.
- Wrap target and wrap.
- Side-set configuration and delays.
- FIFO join.
- Autopush and autopull thresholds.
- Shift direction.
- IRQ flags.
- Underrun behavior.

Prefer a hardware peripheral for standard protocols; use PIO only for timing
the peripherals cannot produce. Never share PIO instruction memory or a GPIO
range between programs without an explicit arbitration plan.

## DMA record

- Channel claimed (`dma_claim_unused_channel`) and released.
- Pacing source and DREQ.
- Transfer size and address increments.
- Ring or chaining configuration.
- Completion IRQ.
- Buffer lifetime and alignment.

## Multicore ownership

- Core 0 owns boot, stdio, USB, and the main scheduler unless documented
  otherwise.
- Core 1 starts through `multicore_launch_core1` with a reserved stack sized
  from the map file.
- Every peripheral, FIFO endpoint, mutex, and shared buffer has exactly one
  owner.
- Shared state uses `mutex_t`, `queue_t`, or the hardware FIFO with a
  documented protocol.
- No stdio from both cores without a lock; no unbounded spin under a lock.
- Flash operations on one core require the other core to be locked out.
