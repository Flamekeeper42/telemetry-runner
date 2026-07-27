"""Telemetry provider selection."""

from .android_sysfs import AndroidSysfsTelemetry
from .basic import BasicTelemetry
from .base import TelemetryProvider

TELEMETRY_MODES = ("auto", "sysfs", "basic", "root")


def create_telemetry_provider(mode: str = "auto") -> TelemetryProvider:
    """Create the requested provider without silently fabricating readings."""
    normalized_mode = mode.lower()
    if normalized_mode not in TELEMETRY_MODES:
        choices = ", ".join(TELEMETRY_MODES)
        raise ValueError(
            f"Unknown telemetry mode {mode!r}; choose one of: {choices}"
        )

    if normalized_mode in {"sysfs", "root"}:
        return AndroidSysfsTelemetry()
    if normalized_mode == "basic":
        return BasicTelemetry()

    if AndroidSysfsTelemetry.is_supported():
        return AndroidSysfsTelemetry()
    return BasicTelemetry()
