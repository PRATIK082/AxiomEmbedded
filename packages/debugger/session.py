# SPDX-License-Identifier: Apache-2.0
"""Dry-run previews for embedded debug sessions.

No backend is launched. The preview builds original argv-style command plans
so a human can review target, probe, artifact and mutating-action approval
before any execution happens elsewhere.
"""

from __future__ import annotations

import re
from pathlib import PurePosixPath
from typing import Any

BACKENDS = ["openocd", "jlink", "probe-rs", "gdb"]
ALLOWED_ACTIONS = [
    "attach",
    "halt",
    "run",
    "reset",
    "step",
    "inspect_registers",
    "read_memory",
    "write_memory",
    "set_breakpoint",
    "clear_breakpoint",
    "flash",
    "rtt_read",
    "rtt_write",
    "detach",
]
MUTATING_ACTIONS = {"halt", "run", "reset", "step", "write_memory", "set_breakpoint", "clear_breakpoint", "flash", "rtt_write"}
ACTION_NOTES = {
    "attach": "Connect to the target without loading an image.",
    "halt": "Halt the core for inspection.",
    "run": "Resume core execution.",
    "reset": "Reset the target and stop or run according to the plan.",
    "step": "Single-step one instruction or source line.",
    "inspect_registers": "Read core registers for evidence.",
    "read_memory": "Read a bounded memory range.",
    "write_memory": "Write bounded bytes to target memory.",
    "set_breakpoint": "Set a breakpoint at an address.",
    "clear_breakpoint": "Remove a breakpoint at an address.",
    "flash": "Program the firmware artifact into target memory.",
    "rtt_read": "Read debug channel output.",
    "rtt_write": "Send bytes to the debug channel.",
    "detach": "Disconnect without further target changes.",
}
TOKEN_RE = re.compile(r"^[A-Za-z0-9_.:+/-]+$")
HEX_DATA_RE = re.compile(r"^(?:[0-9a-fA-F]{2})+$")


def _validate_relative_path(value: Any, name: str, errors: list[str]) -> str | None:
    if value is None or value == "":
        return None
    if not isinstance(value, str):
        errors.append(f"{name} must be a string path")
        return None
    path = value.strip().replace("\\", "/")
    if not path:
        errors.append(f"{name} must not be empty")
        return None
    if path.startswith("/") or re.match(r"^[A-Za-z]:", path):
        errors.append(f"{name} must be repo-relative, not absolute")
        return None
    pure = PurePosixPath(path)
    if ".." in pure.parts:
        errors.append(f"{name} must not contain parent directory traversal")
        return None
    if any(part in ("", ".") for part in pure.parts):
        errors.append(f"{name} contains an invalid path segment")
        return None
    if not TOKEN_RE.match(path):
        errors.append(f"{name} contains unsupported characters")
        return None
    return path


def _validate_address_size(address: Any, size: Any, errors: list[str], need_size: bool) -> tuple[int | None, int | None]:
    parsed_address: int | None = None
    parsed_size: int | None = None
    if address is None:
        errors.append("address is required for this action")
    elif isinstance(address, bool) or not isinstance(address, int):
        errors.append("address must be an integer")
    elif address < 0 or address > 0xFFFFFFFF:
        errors.append("address must be within 32-bit range")
    else:
        parsed_address = address
    if size is not None:
        if isinstance(size, bool) or not isinstance(size, int):
            errors.append("size must be an integer")
        elif size < 1 or size > 65536:
            errors.append("size must be between 1 and 65536 bytes")
        else:
            parsed_size = size
    elif need_size:
        errors.append("size is required for memory read/write actions")
    return parsed_address, parsed_size


def _word_count(size: int | None) -> int:
    if not size:
        return 1
    return max(1, (size + 3) // 4)


def _openocd_steps(target: str, probe: str, steps_input: list[tuple[str, int | None, int | None, str | None, str | None]]) -> list[list[str]]:
    interface = f"interface/{probe}.cfg" if probe else "interface/<probe>.cfg"
    target_cfg = f"target/{target}.cfg"
    base = ["openocd", "-f", interface, "-f", target_cfg]
    commands: list[list[str]] = []
    for action, address, size, firmware, data in steps_input:
        if action == "reset":
            tail = ["-c", "init; reset run; shutdown"]
        elif action == "halt":
            tail = ["-c", "init; halt; shutdown"]
        elif action == "run":
            tail = ["-c", "init; resume; shutdown"]
        elif action == "step":
            tail = ["-c", "init; step; shutdown"]
        elif action == "inspect_registers":
            tail = ["-c", "init; reg; shutdown"]
        elif action == "read_memory":
            tail = ["-c", f"init; mdw 0x{address:08X} {_word_count(size)}; shutdown"]
        elif action == "write_memory":
            tail = ["-c", f"init; mww 0x{address:08X} 0x{data}; shutdown"]
        elif action == "set_breakpoint":
            tail = ["-c", f"init; bp 0x{address:08X}; shutdown"]
        elif action == "clear_breakpoint":
            tail = ["-c", f"init; rbp 0x{address:08X}; shutdown"]
        elif action == "flash":
            tail = ["-c", f"init; program {firmware} verify reset exit"]
        elif action == "attach":
            tail = ["-c", "init; halt"]
        elif action == "detach":
            tail = ["-c", "init; resume; shutdown"]
        elif action == "rtt_read":
            tail = ["-c", "init; rtt setup 0x20000000 1024 \"SEGGER RTT\"; rtt server start 9090 0"]
        else:
            tail = ["-c", f"init; echo \"{action}\"; shutdown"]
        commands.append(base + tail)
    return commands


def _jlink_steps(target: str, speed_khz: int | None, steps_input: list[tuple[str, int | None, int | None, str | None, str | None]]) -> list[list[str]]:
    base = ["JLinkExe", "-Device", target, "-If", "SWD", "-Speed", str(speed_khz or 4000), "-AutoConnect", "1"]
    commands: list[list[str]] = []
    for action, address, size, firmware, data in steps_input:
        if action == "reset":
            command = "r; g; q"
        elif action == "halt":
            command = "h; q"
        elif action == "run":
            command = "g; q"
        elif action == "step":
            command = "s; q"
        elif action == "inspect_registers":
            command = "regs; q"
        elif action == "read_memory":
            command = f"mem32 0x{address:08X}, {_word_count(size)}; q"
        elif action == "write_memory":
            command = f"w4 0x{address:08X}, 0x{data}; q"
        elif action == "set_breakpoint":
            command = f"bp 0x{address:08X}; q"
        elif action == "clear_breakpoint":
            command = f"bc 0x{address:08X}; q"
        elif action == "flash":
            command = f"loadfile {firmware}; r; g; q"
        elif action == "attach":
            command = "h; q"
        elif action == "detach":
            command = "g; q"
        elif action == "rtt_read":
            command = "rtt start; rtt read; q"
        else:
            command = "q"
        commands.append(base + ["-CommanderScript", "<generated-script>", "-ExCommand", command])
    return commands


def _probe_rs_steps(target: str, probe: str, steps_input: list[tuple[str, int | None, int | None, str | None, str | None]]) -> list[list[str]]:
    base = ["probe-rs"]
    probe_args = ["--probe", probe] if probe else []
    commands: list[list[str]] = []
    for action, address, size, firmware, data in steps_input:
        if action == "reset":
            command = ["reset", "--chip", target] + probe_args
        elif action == "halt":
            command = ["attach", "--chip", target] + probe_args + ["--examine"]
        elif action == "run":
            command = ["run", "--chip", target] + probe_args
        elif action == "step":
            command = ["debug", "--chip", target] + probe_args + ["--step"]
        elif action == "inspect_registers":
            command = ["debug", "--chip", target] + probe_args + ["--registers"]
        elif action == "read_memory":
            command = ["read", "--chip", target] + probe_args + [f"0x{address:08X}", str(size)]
        elif action == "write_memory":
            command = ["write", "--chip", target] + probe_args + [f"0x{address:08X}", f"0x{data}"]
        elif action == "set_breakpoint":
            command = ["debug", "--chip", target] + probe_args + ["--break", f"0x{address:08X}"]
        elif action == "clear_breakpoint":
            command = ["debug", "--chip", target] + probe_args + ["--clear-break", f"0x{address:08X}"]
        elif action == "flash":
            command = ["download", "--chip", target] + probe_args + [firmware]
        elif action == "attach":
            command = ["attach", "--chip", target] + probe_args
        elif action == "detach":
            command = ["attach", "--chip", target] + probe_args + ["--release"]
        elif action == "rtt_read":
            command = ["rtt", "attach", "--chip", target] + probe_args
        else:
            command = ["attach", "--chip", target] + probe_args
        commands.append(base + command)
    return commands


def _gdb_steps(target: str, elf: str | None, steps_input: list[tuple[str, int | None, int | None, str | None, str | None]]) -> list[list[str]]:
    base = ["arm-none-eabi-gdb", elf or "<firmware.elf>", "-ex", "target extended-remote :3333"]
    commands: list[list[str]] = []
    for action, address, size, firmware, data in steps_input:
        if action == "reset":
            command = "monitor reset halt"
        elif action == "halt":
            command = "monitor halt"
        elif action == "run":
            command = "continue"
        elif action == "step":
            command = "stepi"
        elif action == "inspect_registers":
            command = "info registers"
        elif action == "read_memory":
            command = f"x/{_word_count(size)}wx 0x{address:08X}"
        elif action == "write_memory":
            command = f"set {{unsigned int}}0x{address:08X} = 0x{data}"
        elif action == "set_breakpoint":
            command = f"break *0x{address:08X}"
        elif action == "clear_breakpoint":
            command = f"clear *0x{address:08X}"
        elif action == "flash":
            command = f"load {firmware}"
        elif action == "attach":
            command = "monitor halt"
        elif action == "detach":
            command = "detach"
        elif action == "rtt_read":
            command = "monitor rtt read"
        else:
            command = "monitor reset halt"
        commands.append(base + ["-ex", command, "-batch"])
    return commands


def preview_debug_session(
    target: str,
    backend: str,
    actions: list[str],
    address: int | None = None,
    size: int | None = None,
    firmware: str | None = None,
    elf: str | None = None,
    data: str | None = None,
    probe: str | None = None,
    speed_khz: int | None = None,
    confirm_mutating: bool = False,
) -> dict[str, Any]:
    """Build a safe dry-run preview for an embedded debug session."""
    errors: list[str] = []
    if not isinstance(target, str) or not target.strip():
        errors.append("target is required")
        clean_target = ""
    else:
        clean_target = target.strip()
        if len(clean_target) > 64 or not TOKEN_RE.match(clean_target):
            errors.append("target must be a short identifier using letters, digits, '.', ':', '_', '+', '-' or '/'")
            clean_target = ""

    if not isinstance(backend, str):
        errors.append("backend must be a string")
        clean_backend = ""
    else:
        clean_backend = backend.strip().lower()
        if clean_backend not in BACKENDS:
            errors.append("backend must be one of: " + ", ".join(BACKENDS))

    clean_actions: list[str] = []
    if not isinstance(actions, list) or not actions:
        errors.append("actions must be a non-empty list")
    else:
        for op in actions:
            if not isinstance(op, str):
                errors.append("each action must be a string")
                continue
            norm = op.strip().lower()
            if norm not in ALLOWED_ACTIONS:
                errors.append(f"unsupported action: {op!r}")
                continue
            if norm not in clean_actions:
                clean_actions.append(norm)

    firmware_path = _validate_relative_path(firmware, "firmware", errors)
    elf_path = _validate_relative_path(elf, "elf", errors)
    if probe is not None:
        if not isinstance(probe, str) or (probe.strip() and (len(probe.strip()) > 64 or not TOKEN_RE.match(probe.strip()))):
            errors.append("probe must be a short identifier without shell characters")
            probe_value = None
        else:
            probe_value = probe.strip() or None
    else:
        probe_value = None
    if speed_khz is not None:
        if isinstance(speed_khz, bool) or not isinstance(speed_khz, int) or not 1 <= speed_khz <= 50000:
            errors.append("speed_khz must be an integer between 1 and 50000")
        speed_value = speed_khz if isinstance(speed_khz, int) and not isinstance(speed_khz, bool) else None
    else:
        speed_value = None

    action_inputs: list[tuple[str, int | None, int | None, str | None, str | None]] = []
    for action in clean_actions:
        parsed_address: int | None = None
        parsed_size: int | None = None
        parsed_data: str | None = None
        if action in ("read_memory", "write_memory"):
            parsed_address, parsed_size = _validate_address_size(address, size, errors, need_size=True)
            if action == "write_memory":
                hex_data = data[2:] if isinstance(data, str) and data.lower().startswith("0x") else data
                if not isinstance(hex_data, str) or not HEX_DATA_RE.match(hex_data):
                    errors.append("data must be an even-length hex string for write_memory")
                elif len(hex_data) // 2 > 256:
                    errors.append("data must be at most 256 bytes for write_memory")
                else:
                    parsed_data = hex_data
        elif action in ("set_breakpoint", "clear_breakpoint"):
            parsed_address, _ = _validate_address_size(address, None, errors, need_size=False)
        elif action == "flash":
            if not firmware_path:
                errors.append("firmware is required for flash")
        elif action == "rtt_write":
            if not isinstance(data, str) or not data.strip():
                errors.append("data is required for rtt_write")
            elif len(data) > 128:
                errors.append("data exceeds 128 characters for rtt_write")
            else:
                parsed_data = data.strip()
        action_inputs.append((action, parsed_address, parsed_size, firmware_path, parsed_data))

    if errors:
        return {
            "status": "error",
            "errors": errors,
            "executed": False,
            "backend": backend if isinstance(backend, str) else "",
            "target": target if isinstance(target, str) else "",
            "actions": clean_actions,
            "approval_required": False,
            "approval_confirmed": False,
            "steps": [],
            "preconditions": [],
            "stop_conditions": [],
            "evidence_expected": [],
            "summary": "Debug session preview was not produced because the request is invalid.",
        }

    mutating = [action for action in clean_actions if action in MUTATING_ACTIONS]
    approval_required = bool(mutating) and not bool(confirm_mutating)
    status = "approval-required" if approval_required else "dry-run"

    if clean_backend == "openocd":
        commands = _openocd_steps(clean_target, probe_value or "", action_inputs)
    elif clean_backend == "jlink":
        commands = _jlink_steps(clean_target, speed_value, action_inputs)
    elif clean_backend == "probe-rs":
        commands = _probe_rs_steps(clean_target, probe_value or "", action_inputs)
    else:
        commands = _gdb_steps(clean_target, elf_path, action_inputs)

    steps: list[dict[str, Any]] = []
    for action, command in zip(clean_actions, commands):
        is_mutating = action in MUTATING_ACTIONS
        steps.append(
            {
                "action": action,
                "mutating": is_mutating,
                "requires_confirmation": is_mutating and not bool(confirm_mutating),
                "note": ACTION_NOTES[action],
                "argv": command,
            }
        )

    evidence_expected = [
        "target identifier, probe path and backend version",
        "exact firmware or ELF artifact hash and source revision",
        "timestamped command transcript and read/write results",
    ]
    if any(action in ("halt", "step", "inspect_registers", "read_memory", "set_breakpoint") for action in clean_actions):
        evidence_expected.append("register and memory values captured as read-only evidence")
    if "flash" in clean_actions:
        evidence_expected.append("pre-flash image identity, post-flash verify result and recovery path")
    if any(action.startswith("rtt") for action in clean_actions):
        evidence_expected.append("channel output with timestamps and decode settings")
    if "write_memory" in clean_actions:
        evidence_expected.append("address, prior value, written bytes and justification")

    preconditions = [
        "Authorized bench target with known board and SoC revision.",
        "Probe wiring, power, ground and voltage levels checked before attach.",
        "Artifact hash and target identity recorded before any mutating action.",
    ]
    if mutating:
        preconditions.append("Human approval recorded for mutating actions before execution.")
    stop_conditions = [
        "Stop on unexpected target reset, power fault, thermal rise or probe disconnect.",
        "Stop before running any command if target identity or artifact hash differs from the plan.",
        "Stop and escalate if a request asks to bypass safety or security controls.",
    ]
    if approval_required:
        summary = (
            "Dry-run preview ready; mutating actions require confirmation: "
            + ", ".join(mutating)
            + ". Nothing was executed."
        )
    else:
        summary = (
            f"Dry-run preview for {len(steps)} action(s) on {clean_backend}; "
            "nothing was executed by this tool."
        )
    return {
        "status": status,
        "backend": clean_backend,
        "target": clean_target,
        "probe": probe_value,
        "speed_khz": speed_value,
        "actions": clean_actions,
        "mutating_actions": mutating,
        "approval_required": approval_required,
        "approval_confirmed": bool(confirm_mutating) if mutating else False,
        "executed": False,
        "steps": steps,
        "preconditions": preconditions,
        "stop_conditions": stop_conditions,
        "evidence_expected": evidence_expected,
        "summary": summary,
    }
