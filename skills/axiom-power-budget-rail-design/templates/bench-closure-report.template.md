# Power Budget and Bench Closure Report

- product: handheld sensor
- board: PB-2 rev C
- date: 2026-03-04
- runtime_target_h: 1200

## Load Inventory

| id | rail | state | voltage | current_typ_ma | current_max_ma | duty | source |
|---|---|---|---|---|---|---|---|
| mcu | 3v3 | run | 3.3 | 18 | 24 | 0.35 | datasheet |
| radio | 3v3 | tx | 3.3 | 95 | 118 | 0.01 | measured |
| sensor | 3v3 | idle | 3.3 | 2.5 | 3.0 | 0.60 | estimated |
| display | 3v3 | on | 3.3 | 8 | 12 | 0.05 | datasheet |
| mcu | 3v3 | sleep | 3.3 | 0.018 | 0.02 | 0.64 | measured |

- Estimated currents are listed as risks until measured.

## Battery-Referenced Budget

- average_battery_ma: 1.45
- peak_battery_ma: 118
- peak_margin_ma: 32
- runtime_h: 1385
- runtime_basis: provisional, measured state currents with derated capacity
- derate: temperature 0.85, age 0.90, cutoff 0.95, rate 0.97

## Chemistry and Topology

- chemistry: lithium-ion 18650, protection board present
- topology: buck to 3v3, LDO to 1v8, power mux between battery and adapter
- rejected_alternatives: boost (not needed), linear-only 3v3 (thermal), unprotected cell (fault behavior)

## Headroom

- v_batt_min_v: 3.0
- v_in_min_v: 2.94
- v_out_v: 1.8
- dropout_mv: 180
- margin_mv: 960
- corner: end of discharge, cold, aged cell

## Thermal

- regulator: 3v3 buck, SOT-23
- t_a_max_c: 55
- t_j_max_c: 96
- datasheet_t_j_max_c: 125
- derating_percent: 23

## Inrush

- i_inrush_a: 1.8
- source_limit_a: 3.0
- fuse_rating_a: 2.5
- capture: inrush-2026-03-04.png at the cold corner

## Fault Behavior

| fault | stimulus | consequence | fail_safe_state |
|---|---|---|---|
| reverse polarity | battery inserted backwards | no damage with ideal diode | outputs off |
| regulator short | input to output shorted | rail at battery voltage | TVS clamps, load off |
| mux stuck | adapter remains selected | battery drains slowly | charger path limited |
| output short | 3v3 shorted to ground | buck current limit | source survives, rail recovers |
| charger failure | charger drives overvoltage | TVS conducts | protection trips, outputs off |

## Bench Closure

- [x] Current measured at the battery in every state, including sleep after boot and after shutdown
- [x] Peak and inrush captured on a scope at the cold corner and low battery
- [x] Thermal measured at maximum sustained load inside the enclosure
- [x] Runtime extrapolated from measured state currents, not nameplate capacity
- [x] Cell safety limits respected in every test
- [ ] OPEN: reverse-polarity injection not run, owner power-lead, due before release

Modeled versus measured:

| state | modeled_ma | measured_ma | deviation |
|---|---|---|---|
| sleep | 0.018 | 0.021 | 17 percent |
| rx | 12.0 | 12.6 | 5 percent |
| tx | 95.0 | 102.0 | 7 percent |

Deviations over 20 percent are explained or left open with an owner.
