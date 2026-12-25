# ml-model-parity

Optional toolpack for edge-ML export and parity checks
(`axiom-edge-ml-inference-integration`, `axiom-ml-data-operations`).

- Purpose: compare an exported model against golden vectors and report
  per-tensor/per-op numerical deltas for the parity report.
- No pip dependency is bundled; the parity runner is an external CLI.
- Facets: generic domain, `mcu`/`mpu`/`soc` platforms.
