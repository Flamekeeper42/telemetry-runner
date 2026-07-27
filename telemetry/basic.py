"""Non-root telemetry using conservative, capability-probed sources."""

import hashlib
import json
import os
import shutil
import subprocess
import time

from .base import TelemetryProvider, TerrainSignal


class BasicTelemetry(TelemetryProvider):
    """Work without root and use Termux:API when it is available."""

    mode_name = "BASIC"
    BATTERY_CACHE_SECONDS = 10.0

    def __init__(self):
        self._battery_command = shutil.which("termux-battery-status")
        self._battery_cache = None
        self._battery_cache_time = 0.0
        self._previous_rx = None
        self._previous_tx = None
        self._previous_network_time = None

    @staticmethod
    def _read_meminfo():
        values = {}
        try:
            with open(
                "/proc/meminfo",
                "r",
                encoding="utf-8",
            ) as handle:
                for line in handle:
                    key, raw_value = line.split(":", 1)
                    fields = raw_value.split()
                    if fields:
                        values[key] = int(fields[0])
        except (OSError, ValueError, IndexError):
            return {}
        return values

    @staticmethod
    def _get_load_average():
        try:
            return tuple(round(value, 3) for value in os.getloadavg())
        except (AttributeError, OSError):
            return None

    @staticmethod
    def _read_network_totals():
        received = 0
        transmitted = 0
        found = False
        try:
            with open(
                "/proc/net/dev",
                "r",
                encoding="utf-8",
            ) as handle:
                for line in handle:
                    if ":" not in line:
                        continue
                    interface, raw_values = line.split(":", 1)
                    if interface.strip() == "lo":
                        continue
                    fields = raw_values.split()
                    if len(fields) < 9:
                        continue
                    received += int(fields[0])
                    transmitted += int(fields[8])
                    found = True
        except (OSError, ValueError):
            return None
        return (received, transmitted) if found else None

    def _refresh_battery(self):
        if not self._battery_command:
            return None

        now = time.monotonic()
        if (
            self._battery_cache is not None
            and now - self._battery_cache_time
            < self.BATTERY_CACHE_SECONDS
        ):
            return self._battery_cache
        if (
            self._battery_cache is None
            and self._battery_cache_time
            and now - self._battery_cache_time
            < self.BATTERY_CACHE_SECONDS
        ):
            return None

        self._battery_cache_time = now
        try:
            result = subprocess.run(
                [self._battery_command],
                capture_output=True,
                check=False,
                text=True,
                timeout=2.0,
            )
            if result.returncode != 0:
                return self._battery_cache
            payload = json.loads(result.stdout)
            if not isinstance(payload, dict):
                return self._battery_cache
            self._battery_cache = payload
        except (
            OSError,
            subprocess.SubprocessError,
            json.JSONDecodeError,
        ):
            pass
        return self._battery_cache

    def get_terrain_signal(self) -> TerrainSignal:
        components = []
        sources = []

        meminfo = self._read_meminfo()
        available_kb = meminfo.get("MemAvailable")
        if available_kb is not None:
            components.append(f"memory:{available_kb}")
            sources.append("memory-available")

        load_average = self._get_load_average()
        if load_average is not None:
            components.append(f"load:{load_average[0]:.3f}")
            sources.append("system-load")

        if self._battery_cache:
            for key in ("current", "temperature", "percentage"):
                value = self._battery_cache.get(key)
                if value is not None:
                    components.append(f"battery-{key}:{value}")
            if any(part.startswith("battery-") for part in components):
                sources.append("termux-api-battery")

        # Process time is always available and reflects work performed by this
        # runtime. It keeps basic mode playable when Android hides host metrics.
        process_time_us = time.process_time_ns() // 1_000
        components.append(f"process-time:{process_time_us}")
        sources.append("process-runtime")

        payload = "|".join(components).encode("utf-8")
        digest = hashlib.blake2b(
            payload,
            digest_size=8,
            person=b"terrain-signal",
        ).digest()
        value = int.from_bytes(digest, "big")
        return TerrainSignal(
            value=value,
            label="SIG",
            display=f"{value & 0xFFFFFF:06X}",
            sources=tuple(sources),
        )

    def get_battery_info(self) -> dict:
        payload = self._refresh_battery()
        if not payload:
            return {
                "available": False,
                "temp": None,
                "current": None,
                "percentage": None,
                "health": "N/A",
                "status": "N/A",
            }

        current_microamps = payload.get("current")
        try:
            current_ma = round(float(current_microamps) / 1000, 1)
        except (TypeError, ValueError):
            current_ma = None

        return {
            "available": True,
            "temp": payload.get("temperature"),
            "current": current_ma,
            "percentage": payload.get("percentage"),
            "health": payload.get("health", "N/A"),
            "status": payload.get("status", "N/A"),
        }

    def get_cpu_info(self) -> dict:
        load_average = self._get_load_average()
        return {
            "available": load_average is not None,
            "speed": None,
            "little": None,
            "big": None,
            "load": load_average[0] if load_average else None,
        }

    def get_gpu_info(self) -> dict:
        return {
            "available": False,
            "model": "N/A",
            "clock": None,
            "load": None,
            "temp": None,
        }

    def get_ram_info(self) -> dict:
        meminfo = self._read_meminfo()
        total_kb = meminfo.get("MemTotal")
        available_kb = meminfo.get("MemAvailable")
        if total_kb is None or available_kb is None:
            return {
                "available": False,
                "used_mb": None,
                "total_mb": None,
                "percent": None,
            }

        used_kb = total_kb - available_kb
        return {
            "available": True,
            "used_mb": round(used_kb / 1024),
            "total_mb": round(total_kb / 1024),
            "percent": round((used_kb / total_kb) * 100, 1),
        }

    def get_thermal_info(self) -> dict:
        battery = self.get_battery_info()
        return {
            "available": battery["available"]
            and battery["temp"] is not None,
            "temp": battery["temp"],
            "source": "battery" if battery["available"] else "N/A",
        }

    def get_network_info(self) -> dict:
        totals = self._read_network_totals()
        if totals is None:
            return {"available": False}

        current_rx, current_tx = totals
        now = time.monotonic()
        if (
            self._previous_network_time is None
            or self._previous_rx is None
            or self._previous_tx is None
        ):
            rx_kbps = 0.0
            tx_kbps = 0.0
        else:
            elapsed = max(now - self._previous_network_time, 0.001)
            rx_kbps = max(
                0.0,
                (current_rx - self._previous_rx) / 1024 / elapsed,
            )
            tx_kbps = max(
                0.0,
                (current_tx - self._previous_tx) / 1024 / elapsed,
            )

        self._previous_rx = current_rx
        self._previous_tx = current_tx
        self._previous_network_time = now

        def display(kilobytes_per_second):
            if kilobytes_per_second > 1024:
                return f"{kilobytes_per_second / 1024:.2f} MB/s"
            return f"{kilobytes_per_second:.1f} KB/s"

        return {
            "available": True,
            "rx_disp": display(rx_kbps),
            "tx_disp": display(tx_kbps),
        }

    def get_capabilities(self) -> dict[str, bool]:
        return {
            "terrain_process_runtime": True,
            "terrain_memory": bool(self._read_meminfo()),
            "terrain_system_load": self._get_load_average() is not None,
            "termux_api_battery": self._battery_command is not None,
            "ram": bool(self._read_meminfo()),
            "network": self._read_network_totals() is not None,
            "gpu": False,
            "board_thermal": False,
        }
