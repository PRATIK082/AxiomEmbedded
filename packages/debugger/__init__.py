# SPDX-License-Identifier: Apache-2.0
"""Deterministic embedded debugging helpers.

Original AxiomEmbedded implementation aligned with the `debugging` skill and
`axiom-debugging-wizard` entry workflow. Everything here is read-only: plan,
discover, decode evidence, or preview a probe session. No function executes a
debug probe, flashes a target, or opens a network connection.
"""

from .faults import decode_fault_snapshot, parse_snapshot
from .planner import plan_debug_request
from .session import preview_debug_session
from .tools import debug_tool_matrix

__all__ = [
    "debug_tool_matrix",
    "decode_fault_snapshot",
    "parse_snapshot",
    "plan_debug_request",
    "preview_debug_session",
]
