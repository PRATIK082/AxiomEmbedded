# Inference integration record -- <model name> on <board>

Artifact type: latency report
Date: <ISO8601>
Author: <name or role>

## Provenance

- model hash: <hash>
- training revision: <rev>
- dataset hash: <hash>
- export tool and version: <name, version>
- export configuration and generation command: <...>
- runtime library and toolchain: <...>

## Export Matrix Row

| Model | Revision | Dataset | Converter | Target | Quantization | Ops | Arena | Accuracy | Parity | Date |
|---|---|---|---|---|---|---|---|---|---|---|
| <name> | <rev> | <hash> | <version> | <board> | <scheme> | <set> | <bytes> | <metric> | <status> | <date> |

## Generated Header

- Path discovered by command: <path>
- Discovery command: <find or content search>
- Header hash and generation time: <...>
- Input shape, dtype, scale, zero point: <...>
- Output shape, dtype, classes, labels: <...>
- arena size constant: <name and value>
- Error codes and version string: <...>

## Porting Layer

- Translation unit: <path>
- Application header: <path>
- Runtime init, invoke, tensor access, error mapping: <...>
- Missing operators implemented inside the layer with tests: <...>
- Generated code edited: no

## Callback Contract

- Input: complete window plus timestamp, sequence, channels, sample rate, overflow flag
- Ownership: producer owns until return; callback copies into a preallocated slot
- Behavior: no allocation, no blocking, no logging, no inference
- Backpressure: no free slot means count a drop and return <code>
- Inference in ISR: no

## Memory and Concurrency

- arena allocation and placement: <static or pool, bytes, map-file excerpt>
- heap after initialization on the sample path: none
- input buffers: double-buffered or pooled, alignment <...>, DMA cache rules <...>
- worker stack high-water: <bytes>
- inference instances: 1; queue depth: <n>; policy: <drop-oldest or block-producer>
- priorities and locks: <...>

## Parity Report

- Golden windows: <path>
- Tolerance: <exact for integer, or epsilon for float with justification>
- Operating points: <...>
- Max absolute difference: <...>
- Class agreement: <...>
- First divergent window: <...>

## Latency and Memory

- p50 latency: <us>; p99 latency: <us>; budget: <us>
- Memory headroom: <bytes, flash and RAM>
- Drop count under stress: <n>
- Soak result: <...>
