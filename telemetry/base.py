"""Telemetry provider contract."""

from abc import ABC, abstractmethod


class TelemetryProvider(ABC):
    """Abstract base class for system telemetry providers."""

    @abstractmethod
    def get_cpu_frequency(self) -> int:
        """Return the terrain-driving CPU frequency in kHz."""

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
