"""Shared formatting, theme palette constants, and path helpers."""

from __future__ import annotations

from pathlib import Path

NAVY_PRIMARY = "#0F172A"
NAVY_SECONDARY = "#1E293B"
TEAL_ACCENT = "#0D9488"
TEAL_LIGHT = "#14B8A6"
AMBER_HIGHLIGHT = "#D97706"
SLATE_MUTED = "#64748B"
BG_LIGHT = "#F8FAFC"
BORDER_SUBTLE = "#E2E8F0"

PRIORITY_LABELS = {
    5: "5 - Critical",
    4: "4 - High",
    3: "3 - Medium",
    2: "2 - Standard",
    1: "1 - Low",
}


def get_project_root() -> Path:
    """Return absolute path to the project root directory."""
    return Path(__file__).resolve().parent.parent


def format_duration_ms(seconds: float) -> str:
    """Format execution time in seconds into human-readable ms or µs."""
    ms = seconds * 1000.0
    if ms < 0.01:
        return f"{seconds * 1_000_000:.2f} µs"
    if ms < 1000.0:
        return f"{ms:.3f} ms"
    return f"{seconds:.3f} s"


def priority_label(level: int) -> str:
    """Return human-readable priority tier label."""
    return PRIORITY_LABELS.get(int(level), str(level))
