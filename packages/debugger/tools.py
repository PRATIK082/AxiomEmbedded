# SPDX-License-Identifier: Apache-2.0
"""Read-only debug tool discovery grouped by debugging subgroup."""

from __future__ import annotations

from typing import Any

from packages.toolchain.detect import detect

CATEGORIES: dict[str, list[str]] = {
    "compiler_toolchain": [
        "arm-none-eabi-gcc",
        "arm-none-eabi-g++",
        "clang",
        "gcc",
        "g++",
        "armclang",
        "iccarm",
        "rustc",
        "cargo",
    ],
    "build_system": ["cmake", "ninja", "make", "west", "pio", "UV4", "idf.py"],
    "debug_probe": [
        "JLinkExe",
        "JLinkGDBServer",
        "openocd",
        "probe-rs",
        "pyocd",
        "st-flash",
        "STM32_Programmer_CLI",
        "gdb",
        "arm-none-eabi-gdb",
        "lldb",
        "cargo-embed",
    ],
    "serial_terminal": ["minicom", "picocom", "socat", "ssh", "telnet"],
    "bus_network": ["candump", "cansend", "canplayer", "tshark", "tcpdump", "ping", "sigrok-cli"],
    "simulator": ["qemu-system-arm", "renode"],
}

HINTS: dict[str, str] = {
    "armclang": "Install Arm Keil MDK or Arm Compiler for Embedded and add armclang to PATH.",
    "iccarm": "Install IAR Embedded Workbench and expose the IAR build tools on PATH.",
    "UV4": "Install Keil MDK uVision and add the UV4 executable to PATH.",
    "JLinkExe": "Install SEGGER J-Link Software Pack and add JLinkExe to PATH.",
    "JLinkGDBServer": "Install SEGGER J-Link Software Pack and use the bundled GDB server.",
    "probe-rs": "Install probe-rs with cargo install probe-rs-tools.",
    "pyocd": "Install pyOCD with pip install pyocd.",
    "cargo-embed": "Install cargo-embed with cargo install cargo-embed.",
    "idf.py": "Install and activate the ESP-IDF environment.",
    "sigrok-cli": "Install sigrok-cli from the sigrok project package for your OS.",
    "candump": "Install can-utils or a SocketCAN-compatible tool suite.",
    "cansend": "Install can-utils or a SocketCAN-compatible tool suite.",
    "canplayer": "Install can-utils or a SocketCAN-compatible tool suite.",
    "tshark": "Install Wireshark/tshark for your OS.",
    "tcpdump": "Install tcpdump or use an approved packet capture tool.",
    "STM32_Programmer_CLI": "Install STM32CubeProgrammer and add its bin directory to PATH.",
}

DEFAULT_HINT = "Install the vendor toolchain or probe utility and ensure it is on PATH."


def debug_tool_matrix(groups: list[str] | None = None) -> dict[str, Any]:
    """Discover debugging tools by category without mutating the host."""
    errors: list[str] = []
    if groups is not None:
        if not isinstance(groups, list) or not all(isinstance(item, str) for item in groups):
            errors.append("groups must be a list of category names")
            selected: list[str] = []
        else:
            unknown = sorted({item for item in groups if item not in CATEGORIES})
            if unknown:
                errors.append("unknown tool group(s): " + ", ".join(unknown))
            selected = [category for category in CATEGORIES if not groups or category in groups]
    else:
        selected = list(CATEGORIES)
    if errors:
        return {
            "status": "error",
            "errors": errors,
            "available_groups": sorted(CATEGORIES),
            "categories": {},
            "available": [],
            "missing": [],
            "summary": "Tool matrix was not produced because the request is invalid.",
        }

    categories: dict[str, dict[str, Any]] = {}
    available: list[str] = []
    missing: list[str] = []
    for category in selected:
        tools: list[dict[str, Any]] = []
        category_available: list[str] = []
        category_missing: list[str] = []
        for name in CATEGORIES[category]:
            result = detect(name)
            record = {
                "name": name,
                "available": bool(result.get("available")),
                "path": result.get("path"),
                "version": result.get("version"),
                "kind": result.get("kind"),
                "install_hint": result.get("install_hint") or HINTS.get(name, DEFAULT_HINT),
            }
            tools.append(record)
            if record["available"]:
                category_available.append(name)
                if name not in available:
                    available.append(name)
            else:
                category_missing.append(name)
                if name not in missing:
                    missing.append(name)
        categories[category] = {
            "available": category_available,
            "missing": category_missing,
            "tools": tools,
        }

    return {
        "status": "ok",
        "groups": selected,
        "categories": categories,
        "available": available,
        "missing": missing,
        "summary": (
            f"Checked {len(available) + len(missing)} tool name(s): "
            f"{len(available)} available, {len(missing)} missing. Read-only discovery; nothing was installed or executed on a target."
        ),
    }
