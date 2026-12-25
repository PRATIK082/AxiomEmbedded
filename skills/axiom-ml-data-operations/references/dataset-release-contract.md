# Dataset Release Contract

A release is a promise that a training run can be reproduced from a version and
a content hash. Everything below exists to keep that promise.

## Immutable layers

| Layer | Contents | Mutability |
|---|---|---|
| Raw snapshot | Acquired files, source, license, collection conditions | Read-only, hashed once |
| Derived staging | Cleaned, labeled, generated copies | Mutable until promoted |
| Release | Validated files plus card and manifests | Frozen, content-addressed |

Work never happens on the raw layer. Labels and synthetic items live in derived
layers with their own version and hash.

## Card fields

- Provenance: source campaign, rig or site, collection conditions, snapshot hash.
- License and privacy: terms, review outcome, personal-data statement.
- Schema: version and stable string class ids with labels.
- Counts: per split and class, reconciled against files on disk.
- Splits: grouping key (rig, subject, session) and an explicit no-synthetic
  statement for validation and test.
- Synthetic data: generator, version, seed, command, output hash, rejection log.
- Feature contract: request, processing, response, version, image digest.
- Known gaps: missing conditions, confounded classes, excluded data.
- Release: semantic version, content hash, downstream reference rule.

## Split policy

- Group by the unit that leaks: a recording, a subject, a session, a rig.
- Never split windows from the same recording across train and test.
- Synthetic items are training aids only and never enter validation or test.
- Test is touched once per model decision; tuning on test is a defect.
- Every split decision is written down, because a random split hides leakage.

## Synthetic provenance

Every generated item carries a generator id and a `synthetic` flag. The manifest
records the generator version, seed, parameters, source assets and licenses, the
transformation chain, per-class counts, and the output hash. Keeping the command
means the set can be regenerated and compared byte for byte.

## Feature parity

The host feature path and the firmware feature path are one contract with two
implementations. Record window, hop, filters, scaling, dtype, endianness, and
channel order on both sides; compare vectors on the same input; accept only an
exact match or a documented tolerance with a written justification. The server
image digest is part of the release identity.

## Release checklist

- Content hash recomputed and equal to the card.
- Counts recounted independently.
- Leakage and duplicate checks re-run on the release.
- Synthetic regeneration matches the recorded output hash.
- Downstream references use version plus hash.
