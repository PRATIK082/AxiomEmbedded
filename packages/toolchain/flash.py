"""Flash/deploy adapter: framework-aware strategies (approval-gated).

Every strategy builds an argv list (never a shell string), probes PATH via
`detect` before touching hardware, and supports `dry_run=True` for a preview.
No strategy performs network access.

Strategies: openocd, picotool-uf2, mpremote, esptool, dfu,
stm32cube-programmer.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

from packages.toolchain.detect import detect

STRATEGIES = ("openocd", "picotool-uf2", "mpremote", "esptool", "dfu",
              "stm32cube-programmer")

_ALIASES = {
    "openocd": "openocd",
    "picotool": "picotool-uf2",
    "picotool-uf2": "picotool-uf2",
    "uf2": "picotool-uf2",
    "mpremote": "mpremote",
    "esptool": "esptool",
    "esptool.py": "esptool",
    "dfu": "dfu",
    "dfu-util": "dfu",
    "stm32cube": "stm32cube-programmer",
    "stm32cube-programmer": "stm32cube-programmer",
    "stm32cubeprogrammer": "stm32cube-programmer",
}


def _firmware_path(firmware: str) -> str:
    return str(Path(firmware).resolve())


def _unavailable(binary: str) -> dict:
    info = detect(binary)
    return {"status": "unavailable", "tool": binary,
            "install_hint": info["install_hint"]}


def _run(cmd: list[str], timeout: int = 120) -> dict:
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return {"status": "ok" if res.returncode == 0 else "failed",
            "returncode": res.returncode,
            "stdout_tail": (res.stdout or "")[-2000:],
            "stderr_tail": (res.stderr or "")[-2000:]}


def flash_openocd(firmware: str, target_cfg: str = "target/stm32f4x.cfg",
                  interface_cfg: str = "interface/stlink.cfg", timeout=120) -> dict:
    if not detect("openocd")["available"]:
        return _unavailable("openocd")
    cmd = ["openocd", "-f", interface_cfg, "-f", target_cfg,
           "-c", f"program {_firmware_path(firmware)} verify reset exit"]
    return _run(cmd, timeout)


def _cmd_picotool(firmware: str, **kw) -> list[str]:
    cmd = ["picotool", "load", _firmware_path(firmware)]
    if kw.get("target"):
        cmd += ["-t", str(kw["target"])]
    return cmd


def _cmd_mpremote(firmware: str, **kw) -> list[str]:
    cmd = ["mpremote"]
    if kw.get("port"):
        cmd += ["connect", str(kw["port"])]
    remote = kw.get("remote") or Path(firmware).name
    return cmd + ["fs", "cp", _firmware_path(firmware), f":{remote}"]


def _cmd_esptool(firmware: str, **kw) -> list[str]:
    cmd = ["esptool", "--chip", str(kw.get("chip") or "auto")]
    if kw.get("port"):
        cmd += ["--port", str(kw["port"])]
    cmd += ["--baud", str(kw.get("baud") or 460800),
            "write_flash", str(kw.get("address") or "0x0"), _firmware_path(firmware)]
    return cmd


def _cmd_dfu(firmware: str, **kw) -> list[str]:
    cmd = ["dfu-util", "-a", "0", "-D", _firmware_path(firmware)]
    if kw.get("address"):
        cmd += ["-s", str(kw["address"])]
    return cmd


def _cmd_stm32cube(firmware: str, **kw) -> list[str]:
    port = str(kw.get("port") or "SWD")
    address = str(kw.get("address") or "0x08000000")
    return ["STM32_Programmer_CLI", "-c", f"port={port}", "-w",
            _firmware_path(firmware), address, "-v", "-rst"]


_BUILDERS = {
    "openocd": lambda firmware, **kw: [
        "openocd", "-f", kw.get("interface_cfg") or "interface/stlink.cfg",
        "-f", kw.get("target_cfg") or "target/stm32f4x.cfg",
        "-c", f"program {_firmware_path(firmware)} verify reset exit"],
    "picotool-uf2": _cmd_picotool,
    "mpremote": _cmd_mpremote,
    "esptool": _cmd_esptool,
    "dfu": _cmd_dfu,
    "stm32cube-programmer": _cmd_stm32cube,
}


def flash(tool, firmware, dry_run: bool = False, **kw):
    """Build and (unless dry_run) run one flash strategy.

    Returns a preview with the exact argv on dry_run, an `unavailable` result
    with an install hint when the binary is missing, and never uses a shell.
    """
    canonical = _ALIASES.get((tool or "").lower())
    if not canonical:
        return {"status": "error", "message": f"unknown flash tool: {tool}",
                "strategies": list(STRATEGIES)}
    cmd = _BUILDERS[canonical](firmware, **kw)
    if dry_run:
        return {"status": "dry-run", "tool": canonical,
                "firmware": firmware, "command": cmd}
    if not detect(cmd[0])["available"]:
        return _unavailable(cmd[0])
    return _run(cmd, int(kw.get("timeout") or 120))
