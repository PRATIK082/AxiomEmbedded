# Renode simulation adapter

Contract for Renode project bundles owned by
`axiom-renode-model-fidelity`. Skeletons live in `templates/`.

## Project files

| File | Owns | Pinned by |
|---|---|---|
| `.repl` | Emulated CPU, memories, peripherals, IRQ topology, board wiring | model revision and sha256 |
| `.resc` | Machine creation, platform and image load, analyzers, terminals, execution control | script sha256 plus every included file |
| `.robot` | Executable checks, stimulus, assertions, setup and teardown | suite sha256 and keyword library version |
| `.elf` | Exact firmware from the project revision and toolchain | sha256, source revision, toolchain id |

The `.repl` describes modeled behavior, not the electrical truth of the
board. It never replaces the board profile under `hardware/boards/`.

## Bundle layout

    <project>/
      boards/<board>.repl
      tests/<suite>.resc
      tests/<suite>.robot
      build/<firmware>.elf        # build output, not committed
      run_manifest.yaml          # filled from templates/run_manifest.yaml

## Rules

- One command, recorded verbatim with its working directory.
- Every input hash is verified before the run; a mismatch fails fast.
- Virtual time, no network, fixed test order, zero retries by default.
- A flaky test is quarantined with a reason, not retried silently.
- Generated files are never hand-edited; change the source instead.
- Paths resolve relative to the script location with one path syntax.
- A passing test never upgrades a fidelity class; only new evidence does.

Templates: `templates/board.repl`, `templates/project.resc`,
`templates/boot.robot`, `templates/run_manifest.yaml`.
