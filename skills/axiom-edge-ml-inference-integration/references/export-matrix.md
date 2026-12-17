# Export matrix and parity tolerance

## Export matrix

Append-only. A new export adds a row; it never overwrites history.

| Column | Meaning |
|---|---|
| model and revision | Name plus training revision |
| dataset hash | Exact dataset that produced the model |
| converter version | Export tool and version |
| target | Board, MCU class, runtime |
| quantization | Scheme and parameters |
| operator set | Ops emitted by the converter |
| arena size | Bytes from the generated constant |
| accuracy metrics | Host-side validation numbers |
| parity status | Pass, fail, or not run |
| date | When the row was recorded |

Every deployed binary maps to exactly one row.

## Parity tolerance

- Integer requantized outputs: exact equality unless the runtime documents
  otherwise.
- Floating point: a small epsilon, justified by accumulated rounding and the
  number of layers, never chosen after seeing the result.
- Record maximum absolute difference, class agreement, and the first
  divergent window.
- Compare several operating points, not one.
- A parity pass proves implementation equivalence, not model quality.
