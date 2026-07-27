"""Telemetry provider contract."""

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class TerrainSignal:
    """One numeric sample used to build deterministic terrain."""

    value: int
    label: str
    display: str
    sources: tuple[str, ...]


class TelemetryProvider(ABC):
    """Abstract base class for system telemetry providers."""

    mode_name = "UNKNOWN"

    @abstractmethod
    def get_terrain_signal(self) -> TerrainSignal:
        """Return one terrain-driving sample and its provenance."""

    @abstractmethod
    def get_battery_info(self) -> dict:
        """Return battery measurements for the dashboard."""

    @abstractmethod
    def get_cpu_info(self) -> dict:
        """Return CPU measurements for the dashboard."""

    @abstractmethod
    def get_gpu_info(self) -> dict:
        """Return GPU measurements for the dashboard."""

    @abstractmethod
    def get_ram_info(self) -> dict:
        """Return memory measurements for the dashboard."""

    @abstractmethod
    def get_thermal_info(self) -> dict:
        """Return board thermal measurements for the dashboard."""

    @abstractmethod
    def get_network_info(self) -> dict:
        """Return network measurements for the dashboard."""

    @abstractmethod
    def get_capabilities(self) -> dict[str, bool]:
        """Describe which measurement families are currently available."""
