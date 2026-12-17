# Fault Injection Matrix

Every row is a bench test with a stimulus, an expected consequence, a required
fail-safe state, and a measurement. A row without a measured result stays open
with an owner.

| Fault | Stimulus | What to measure | Pass condition |
|---|---|---|---|
| Reverse polarity | Battery inserted backwards | Rail voltages, current, temperature | No damage; outputs off; protection survives |
| Overvoltage | Adapter driven above the rail maximum | Clamp voltage, load current | TVS clamps below every absolute maximum |
| Regulator short | Input shorted to output on the bench | Downstream rail, load state | Load protected; source survives |
| Mux stuck | Force one source selected | Source currents, backfeed | No cross-conduction; reverse current blocked |
| Output short | Rail shorted to ground | Regulator current, temperature | Current limit holds; recovery after removal |
| Brownout | Battery sagged under peak | MCU reset threshold versus regulator minimum | Reset trips before the rail goes invalid |
| Unplug under load | Battery removed during write | Flash integrity, boot state | Device boots, no corrupt state |
| Charger failure | Charger forced on | Rail voltage, cell current | Protection trips; no cell overcharge |
| Power mux crossover | Both sources present and removed | Glitch on the rail | No reset; priority honored |
| Inrush | Cold corner, weak cell | Peak current, sag | Under source, fuse, and connector limits |

## Method

- State the instrument, range, shunt, and calibration for each current
  measurement.
- Capture peaks and inrush on a scope, not with an average meter.
- Run the matrix at the cold corner and at end of discharge, not only at room
  temperature with a fresh cell.
- Respect cell charge and discharge limits in every test; abuse testing needs a
  written safety plan and an attended bench.

## Reporting

- Each row records: pass, fail, or open; measured value; owner for open rows.
- A deviation over 20 percent between model and measurement invalidates the
  model until explained.
- Never close a row from a datasheet number; only a measurement closes it.
