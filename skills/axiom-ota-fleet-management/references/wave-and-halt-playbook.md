# Wave and Halt Playbook

A rollout is a sequence of gates, not a timer. Each wave has an audience, an
observation window, numeric halt criteria, and a named owner who decides.

## Wave ladder

| Wave | Audience | Typical size | Exit condition |
|---|---|---|---|
| 0 | Lab fleet | 0 percent of production | Every failure mode observed and explained |
| 1 | Canary across hardware revisions | about 1 percent | Full window with no halt criterion tripped |
| 2 | Early adopters | 5 to 10 percent | Same, plus support load within plan |
| 3 | Half the fleet | 50 percent | Same, plus reconciliation converged |
| 4 | Full fleet, decommissioned excluded | 100 percent | Closure record complete |

Cohorts are defined by hardware revision, region, connectivity class, and build
date. Mixing cohorts inside a wave is recorded, never accidental.

## Halt criteria

Each criterion is numeric, has an owner, and is measured over a full duty cycle
(sleep, wake, power cycle, worst-case network).

- Boot failure rate.
- Rollback rate.
- Crash and watchdog reset rate.
- Devices unreachable after the update window.
- Support ticket rate against baseline.
- Reconciliation stuck-device rate above plan.

A tripped criterion pauses the wave automatically. Resuming requires a written
decision by the owner: what was investigated, what changed, why the next wave is
safe.

## Stuck-device classes

Offline, storage full, download failure, verification failure, install failure,
boot failure, user deferral. Each class has an owner and a next action. A device
counts as updated only when it reports the target version from the running slot.

## Rollback triggers

- Boot-attempt counter exhausted.
- Health check fails after boot.
- Watchdog reset loop.
- Manual decision by the halt owner.

Rollback is rehearsed in the lab including a power cut, and its data
compatibility is designed before the rollout: two-phase migration so the old
version still reads the data during the observation window. The anti-rollback
interaction is designed before the incident, not during it.

## Closure

Archive the final fleet state and per-device history, list quarantined devices
with owners, and publish release notes with known issues.
