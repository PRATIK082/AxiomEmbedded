# Dataset Card

- dataset: vibration-fault-window
- created_at: 2026-03-01
- owner: data-operations

## Provenance

- source: acquisition campaign AC-14, rig R-2
- collection_conditions: 25 C ambient, 1 kHz sample rate, 3 axes
- snapshot_hash: 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
- raw_snapshot: read-only, hashed per file

## License and Privacy

- license: project-internal, export review recorded
- privacy_review: complete, no personal data
- pii: none

## Schema

- schema_version: 3
- classes:
  - id: normal
    label: Normal
  - id: imbalance
    label: Imbalance
  - id: looseness
    label: Looseness

## Counts

| split | class | count |
|---|---|---|
| train | normal | 1200 |
| train | imbalance | 640 |
| validation | normal | 260 |
| validation | imbalance | 120 |
| test | normal | 250 |
| test | imbalance | 130 |

## Splits

- train: sessions 1-18, grouped by rig and session
- validation: sessions 19-22, no synthetic items
- test: sessions 23-26, no synthetic items, never used for tuning

## Synthetic Data

- generator: imbalance-augmenter
- generator_version: 2.1.0
- seed: 7
- command: augment --config synth-v2.yaml --seed 7
- output_hash: 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
- rejection_log: 43 generated items discarded as unrealistic

## Feature Contract

- request: sample_rate, window, hop, channels, dtype, calibration
- processing: band-pass v4, normalization per window, int16 scaling
- response: feature names in order, shape, dtype, units, version
- version: 2
- image_digest: 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef

## Known Gaps

- Low representation of cold-temperature recordings.
- Imbalance class is confounded with one rig mount.

## Release

- version: 1.0.0
- content_hash: 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
- downstream_reference: use version plus content hash, never a mutable path
