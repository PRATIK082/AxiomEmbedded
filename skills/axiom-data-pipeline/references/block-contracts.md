# Block Family Contracts

Deep contracts for the six custom block families. Section 4 of SKILL.md is
the decision surface; this file is the detail. Read the matching family
section before writing or reviewing a block.

## 1. Learning Block Contract

A learning block trains a model on features produced by the input and
processing blocks.

### CLI arguments
- `--data-directory` (processed data), `--out-directory` (artifacts),
  `--info-file` (JSON with classes, mode, input shape, int8 flags, time limits;
  absent in local runs).
- `--epochs`, `--learning-rate` only when the block declares no custom
  parameters; once it declares one, declare `epochs` (and `learning-rate` when
  the trainer exposes it) yourself.
- One `--<param> <value>` per parameter entry: int/float/select as value,
  string quoted, boolean `1`/`0`, flag present or omitted. Bucket, dataset,
  and secret types are not available here.

### Dataset layout reality check
The data directory holds `X`/`Y` arrays for train and test splits plus a sample
details JSON; the test split is the validation split and the arrays are
features, not raw samples.

1. List the directory with file names and sizes; load with memory mapping and
   print `shape` and `dtype`.
2. Derive the input shape from `X_train.shape[1:]`, never from the docs.
3. Inspect `Y`: classification may be one-hot 2-D, a structured integer array
   (label index, sample ID, slice start, slice end), or JSON text for object
   detection (even with a `.npy` extension). Object detection `X` is
   `(N, height, width, channels)`, boxes are pixels, and label indices may be
   1-based -- verify against the class list. Anomaly detection may have an
   empty test split with nominal data in train.
4. Images arrive in training channel order, already scaled per the declared
   input scaling; do not rescale blindly. Class names may exist only in the
   info file.

State in the run log: file, shape, dtype, and the branch taken. Never coerce
silently (see the docs-vs-reality rule in SKILL.md).

### Output artifact table
Write at least one of these artifact kinds to the output directory:

| Artifact | Form | Platform conversion |
|---|---|---|
| Zipped SavedModel | top-level saved model directory | float32 + int8 TFLite |
| ONNX model | int8, float16, or float32 I/O | both TFLite variants |
| TFLite float | float32 I/O | used as-is |
| TFLite int8 | int8 (not uint8) I/O | used as-is |
| Pickled classical model | pinned converter library version | limited pipelines |

Object detection models must end in a supported last layer; anomaly blocks
output a score (1-D) or a score grid (2-D). Prefer the simplest artifact and
hand-convert only for quantization control.

### parameters.json
Object form: `version`, `type: machine-learning`, `info` (name, description,
`operatesOn`, `requiresGpu`, `repositoryUrl`), and a `parameters` array of
`{name, value, type, param, help}` items. `param` becomes the CLI flag
(kebab-case, no leading dashes); `name` is the form label, `help` the tooltip,
`value` the default. `select` adds `valid`; `optional` renders as "click to
set"; `showIf` shows conditionally; `section: advanced` moves it under
advanced settings. `operatesOn` is object detection, audio, image, regression,
or other; object detection also needs the last-layer key. Input scaling must
match what the training code assumes.

### Dockerfile rules
Work directory `/app` (never `/home` or `/data`); `ENTRYPOINT` last with
unbuffered output; install dependencies before copying the source tree; no
runtime downloads (bake pretrained weights); GPU base image only when training
cannot run on CPU.

## 2. Deployment Block Contract

A deployment block turns a trained model into a downloadable artifact.
It receives one argument pointing at a metadata file; the file names the
input and output folders.

- The input folder contains the exported SDK, model parameters, the model
  file, and trained artifacts. List it rather than assuming names.
- Copy what is needed into a local scratch directory before heavy work: input
  and output may be network storage.
- Run the build, then write exactly one packaged artifact into the output
  folder. One output, not several loose files.
- Every parameter entry gets a matching argument. `showIf` works as in other
  families.
- `info` flags decide platform behavior: mount training data, grant network
  plus API key (privileged, off by default), show the optimization picker,
  show the compiler toggle, append extra CLI arguments, and set the UI
  category.
- Test with the runner against real project data, then with the raw container
  and a hand-written metadata file.
- Compute limits and maximum run time are set in the platform UI, not in the
  parameter file.

## 3. Processing Block Contract

A processing block is a long-running HTTP server, not a run-once script.

### HTTP interface
| Method | Path | Returns |
|---|---|---|
| GET | `/` | Plain-text block description |
| GET | `/parameters` | The parameter file as JSON |
| POST | `/run` | Features (and graphs) for one sample |
| POST | `/batch` | Features for many samples |

Request headers carry project and sample IDs (single ID on `/run`, ID list on
`/batch`).

`/run` body fields: `features` (flattened window), `axes`, `sampling_freq`,
`draw_graphs`, `project_id`, `implementation_version`, `params`,
`calculate_performance`, `named_axes`. `/batch` is the same except `features`
is an array of arrays, there is no `draw_graphs`, `project_id`, or
`calculate_performance`, and a `state` string carries state between samples
for blocks that declare it.

Parameter names arrive with dashes replaced by underscores: `scale-axes`
arrives as `params.scale_axes`. Mirror each parameter as a keyword argument
with the underscore name or the call fails.

Response fields: `success`, `features`, `graphs` (empty unless requested),
`labels` (one name per feature), `fft_used` (FFT lengths, so MCUs can drop
unused tables), `output_config`, and `state_string`. `output_config` shapes:
flat width, spectrogram width/height, image width/height/channels/frames. The
declared shape must match the feature count exactly.

**Failures are HTTP 200 with `success: false` and an error message.** Always
check the body.

### Input layout
- Time series: `[s0_ax0, s0_ax1, ..., s1_ax0, ...]` -- interleaved by sample,
  row-major. Reshape to `(-1, len(axes))` and slice per axis.
- Images: the first values are width and height, each later value is one
  packed RGB pixel; unpack and scale as the built-in image block does.

### parameters.json
- `parameters` is an array of groups (`{group, items}`), unlike other families.
- `cppType` names the on-device feature extraction function; keep it unique
  and snake_case. The server port must equal the container `EXPOSE`.
- A dimensionality-reduction visualization hint is used for high-dimensional
  output.
- An implementation-version value reaches the block, so behavior can change
  without breaking existing impulses; gate new parameters on it.
- Other info keys cover input axes, state between batch calls, convolution
  hints, feature importance, auto-tune, supported targets, and normalization
  opt-out.
- Processing-only parameter fields gate items by implementation version and
  can emit a generated define into the exported library.

### Graphs
Only build graphs when requested. `linear`/`logarithmic` graphs take a series
map and a shared axis; image graphs take a base64 payload with a MIME type.
Return plain Python numbers, not nested NumPy scalars, or JSON encoding fails.

### Container rules
Work directory `/app`; entrypoint starts the server; listen on all
interfaces, not loopback; threaded server for concurrent requests; pinned
dependencies; no runtime network.

### On-device feature extractor
The platform does not generate device code for custom processing blocks.
After export, the model parameters header forward-declares the feature
extraction function for the block's `cppType`. Implement it in the
application: read input with the signal callback (interleaved by axis,
exactly like `/run`); cast the config pointer to the generated config struct
for parameter values; write `rows * cols` floats into the output matrix and
return the OK code.
**Parity gate:** run one sample through the Python block and the C++ function
and compare value by value, same length and order, tolerance for float noise
only. A mismatch means the device extractor is wrong, not the model.

## 4. Transformation Block Contract

A transformation block pre-processes organization data, fetches external data,
or runs a generic cloud job.

### Operating modes
| Mode | Input | Runs | Visibility |
|---|---|---|---|
| `file` | one file per run | many in parallel | transformation jobs |
| `directory` | one directory per run | many in parallel | transformation jobs |
| `standalone` | nothing passed in | one run | jobs and/or data sources by flags |

### Arguments
Every parameter entry becomes `--<param> <value>`. The platform also passes:
`--in-file` (file mode), `--in-directory` (directory mode), `--out-directory`
(file and directory modes), `--hmac-key` (or `0` when none exists),
`--metadata` (stringified JSON when the block declares metadata), and
`--upload-category` / `--upload-label` when results are imported.

Parameter types: int/float/select as value; string quoted; boolean `1`/`0`;
flag present or omitted; bucket/dataset as the name; **secret as an
environment variable named by `param`, not an argument.**

### Environment
Always: API endpoint, organization API key, ingestion host, organization ID,
and the last successful run ID inside a data pipeline. Project ID and project
API key only when the block is a project data source. All values are strings.
Declare custom variables in `info.requiredEnvVariables`; never hardcode
credentials and never print the API key.

### Storage buckets
Organization buckets mount as paths (for example `/mnt/<bucket-name>`),
selected at init. The mount list lives in the block info and can be edited in
the platform afterwards. Forgetting to select a bucket is the usual reason it
is missing at runtime.

### Outputs and metadata
- Write results into the output directory only; the job's output rule decides
  where they land (no subfolders, per input item, or full input path).
- Exit 0 on success, non-zero on failure. A script that never exits leaves the
  job running forever.
- To change a data item's metadata, write a metadata JSON into the output
  directory: `{"version": 1, "action": "add|replace|replace-checks",
  "metadata": {"key": "value"}}`. `add` merges, `replace` clears then adds,
  `replace-checks` clears keys with the check prefix then adds. Values are
  strings. Start from the input metadata so existing keys are not lost.

### parameters.json
`type: transform` with info keys: name, description, `operatesOn`
(file/directory/standalone), mount points, metadata flag, fixed CLI arguments,
extra-arguments flag, data-source/job visibility flags. `parameters` is a flat
array; dashes are not converted, so the script must accept the exact spelling.
Compute limits and run time are set in the platform UI.

## 5. AI Labeling Block Contract

A standalone transformation block with the AI-action type. It labels a
selection of samples with a model or a large language model.

### Preview/apply duality
| Run | Trigger | Required behavior |
|---|---|---|
| Preview | label preview data | Stage changes only: `--propose-actions <job-id>` is passed |
| Apply | label all data | Write changes directly; no `--propose-actions` |

- Arguments: `--data-ids-file` always; `--propose-actions` in preview; accept
  the standalone transformation arguments with lenient parsing.
- The IDs file is documented as an object with an `ids` key but examples use a
  bare array. Accept both: `data["ids"] if isinstance(data, dict) else data`.
- **In preview mode never call a direct write endpoint.** Call the proposed-
  changes endpoint with the job ID and the changes instead.
- **Stage every sample**, even when nothing changes (empty change set), so the
  preview shows a complete result.
- Read samples with the project API key; fetch media (image/audio) for the
  model input.

### What to write per data type
| Task | Apply | Preview key |
|---|---|---|
| Single label | edit label | `label` |
| Bounding boxes | set boxes | `boundingBoxes` |
| Time-ranged labels | set structured labels | `structuredLabels` |
| Metadata | set metadata | `metadata` |
| Disable a sample | disable | `isDisabled` |

- Bounding boxes are in pixels (`x`, `y`, `width`, `height`, `label`); read the
  image dimensions before converting model output.
- Add a `labeled_by` metadata key so results can be filtered later.
- Respect user parameters: delete-existing flag, minimum confidence, object
  size limits.
- Remote calls: timeout, retry with backoff, optional concurrency, handle rate
  limits. Fail early with a clear message for missing environment variables,
  bad parameters, or invalid labels.
- The block runner does not support these blocks. Test order: script in
  preview mode, script on one sample without preview in a scratch project,
  container, then preview after push.

## 6. Synthetic Data Block Contract

A standalone transformation block with the synthetic-data type. It generates
samples and uploads them through the ingestion endpoint.

- The platform passes a synthetic-data job ID. Send it as the job header on
  every upload so the platform can show a live preview while the job runs.
- Accept the standalone transformation arguments leniently.

### Upload contract
- Endpoint: `POST https://ingestion.<host>/api/{training|testing|split}/files`;
  `split` sends roughly 80/20 to training/testing. Build the host from the
  environment, never hardcode it.
- Auth header: project API key. File as multipart field `data`.
- Optional headers: label (or no-label when labels come from boxes), metadata
  JSON, bounding boxes JSON, disallow duplicates, add date-based ID, and the
  job ID.
- Bounding boxes: `{label, x, y, width, height}` in pixels, all numbers, one
  image per request; the project's labeling method must support boxes or they
  are silently discarded.
- **Verify per file even on HTTP 200:** check the top-level success flag and
  each file entry's success flag.
- Unique names (`<label>.<epoch>.<index>.<ext>`) or a server-added unique ID.
- Tag metadata (`generated_by`, prompt, model) so synthetic data can be
  filtered in or out later.

### Behavior
- Support a dry-run mode (`--skip-upload` plus an output directory) for local
  testing.
- Randomize variation per sample (voice, speed, seed, position).
- Pad or normalize output to what the project expects (minimum length,
  sampling rate, image size).
- Upload sample by sample so partial results stay in the project.
- The block runner does not support these blocks; test direct with uploads
  off, then against a scratch project, then the container, then the platform
  preview.
