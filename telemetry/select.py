"""Telemetry provider selection."""

from .android_root import AndroidRootTelemetry
from .basic import BasicTelemetry
from .base import TelemetryProvider

TELEMETRY_MODES = ("auto", "root", "basic")


def create_telemetry_provider(mode: str = "auto") -> TelemetryProvider:
    """Create the requested provider without silently fabricating readings."""
    normalized_mode = mode.lower()
    if normalized_mode not in TELEMETRY_MODES:
        choices = ", ".join(TELEMETRY_MODES)
        raise ValueError(
            f"Unknown telemetry mode {mode!r}; choose one of: {choices}"
        )

    if normalized_mode == "root":
        return AndroidRootTelemetry()
    if normalized_mode == "basic":
        return BasicTelemetry()

    if AndroidRootTelemetry.is_supported():
        return AndroidRootTelemetry()
    return BasicTelemetry()
