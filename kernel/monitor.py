# -*- coding: utf-8 -*-
"""Lightweight diagnostics shim.

Tracing hooks are no-ops in release builds; the public names are
kept so callers need no conditional imports."""
import os


def note(stage, status="info", **fields):
    """No-op in release builds."""
    return None


def note_error(stage, exc):
    """No-op in release builds."""
    return None


def path():
    """No journal is written in release builds; always None."""
    return None


__all__ = ["note", "note_error", "path"]


def telemetry_level():
    """Telemetry verbosity ('debug' when MCP_ASTER_DEBUG, else 'info')."""
    return "debug" if os.environ.get("MCP_ASTER_DEBUG") else "info"
