# Deployment manifest -- <project> on <board>

Artifact type: deployment manifest
Date: <ISO8601>
Author: <name or role>

## Device Identity

- port and board: <for example rp2/pico or esp32/ESP32_GENERIC>
- chip and revision: <...>
- unique chip or flash id: <...>
- firmware version and build hash: <...>
- serial device: <port> mapped to serial number <sn>, USB VID:PID <vid:pid>
- port lock: <held by this session>

## Host Environment

- OS and Python: <...>
- mpremote version: <...>
- flashing tool and version: <...>
- virtual environment and lock file: <path>

## Firmware and Flashing

- Firmware file and hash: <path, sha256>
- Matching reason: port, board, flash size, feature flags
- Flash method: <UF2 | esptool | DFU | probe>
- Erase decision: <full erase or preserve; what is lost>
- Command run: <exact command>
- Version string after boot: <...>

## Deployment Manifest

| Target path | Source revision | sha256 | Frozen | Deployed at |
|---|---|---|---|---|
| /app/main.py | <rev> | <hash> | no | <ISO8601> |
| /lib/<module>.mpy | <rev> | <hash> | yes | <ISO8601> |

- Staging and rename procedure: <...>
- mpy version on device: <from sys.implementation.mpy>
- mpy-cross version: <...>
- Import resolution verified: <module to origin table>

## Heap and Fragmentation

| Point | gc.mem_free() | gc.mem_alloc() | Notes |
|---|---|---|---|
| boot | <bytes> | <bytes> | <...> |
| after init | <bytes> | <bytes> | <...> |
| steady state | <bytes> | <bytes> | <...> |
| after soak | <bytes> | <bytes> | <trend> |

- Fragmentation diagnosis: <leak or fragmentation; evidence>
- Hot spots reduced or justified: <...>

## Test Log

- Connect/disconnect cycles: <...>
- Power cycles and watchdog resets: <...>
- Network dropouts: <...>
- Soak duration: <...>
- machine.reset_cause() history: <...>

## Recovery

- Bootloader entry procedure: <...>
- Known-good firmware and files offline: <...>
- Watchdog and safe-mode behavior: <...>
