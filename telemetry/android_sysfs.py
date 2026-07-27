"""Android telemetry read from device-specific sysfs interfaces."""

import os
import time

from .base import TelemetryProvider, TerrainSignal


class AndroidSysfsTelemetry(TelemetryProvider):
    """Read the sysfs paths used by the original Snapdragon prototype."""

    mode_name = "ANDROID SYSFS"

    def __init__(self):
        self.previous_rx = None
        self.previous_tx = None
        self.previous_network_time = None
        self.is_first_network_sample = True

    @staticmethod
    def _read_number(filepath, divisor=1):
        try:
            with open(filepath, "r", encoding="utf-8") as handle:
                value = float(handle.read().strip())
            return round(value / divisor, 2)
        except (OSError, ValueError):
            return None

    @staticmethod
    def _read_text(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as handle:
                return handle.read().strip()
        except OSError:
            return "N/A"

    @staticmethod
    def is_supported() -> bool:
        """Return true when at least one CPU-frequency node is readable."""
        base_path = "/sys/devices/system/cpu"
        try:
            directories = os.listdir(base_path)
        except OSError:
            return False

        for directory in directories:
            if not (
                directory.startswith("cpu")
                and directory[3:].isdigit()
            ):
                continue
            path = os.path.join(
                base_path,
                directory,
                "cpufreq/scaling_cur_freq",
            )
            if os.path.isfile(path) and os.access(path, os.R_OK):
                return True
        return False

    @staticmethod
    def _get_network_path():
        candidates = (
            "/sys/class/net/wlan0/statistics/",
            "/sys/class/net/rmnet_data0/statistics/",
        )
        for candidate in candidates:
            if os.path.exists(os.path.join(candidate, "rx_bytes")):
                return candidate
        return None

    def get_cpu_frequency(self):
        try:
            frequencies = []
            base_path = "/sys/devices/system/cpu"
            if os.path.exists(base_path):
                for directory in os.listdir(base_path):
                    if directory.startswith("cpu") and directory[3:].isdigit():
                        path = os.path.join(
                            base_path,
                            directory,
                            "cpufreq/scaling_cur_freq",
                        )
                        if os.path.exists(path):
                            with open(
                                path,
                                "r",
                                encoding="utf-8",
                            ) as handle:
                                frequencies.append(int(handle.read().strip()))
            if frequencies:
                return int(sum(frequencies) / len(frequencies))
        except (OSError, ValueError):
            pass
        return None

    def get_terrain_signal(self) -> TerrainSignal:
        frequency = self.get_cpu_frequency()
        if frequency is None:
            raise RuntimeError(
                "Android sysfs mode could not read CPU-frequency telemetry. "
                "Try --telemetry basic or --telemetry auto."
            )
        return TerrainSignal(
            value=frequency,
            label="CLK",
            display=f"{frequency / 1000:.1f} MHz",
            sources=("cpu-frequency",),
        )

    def get_battery_info(self) -> dict:
        battery_path = "/sys/class/power_supply/battery"
        temperature = self._read_number(
            os.path.join(battery_path, "temp"),
            divisor=10,
        )
        current = self._read_number(
            os.path.join(battery_path, "current_now"),
            divisor=1000,
        )
        health = self._read_text(os.path.join(battery_path, "health"))
        status = self._read_text(os.path.join(battery_path, "status"))
        return {
            "available": any(
                value is not None for value in (temperature, current)
            )
            or health != "N/A"
            or status != "N/A",
            "temp": temperature,
            "current": current,
            "percentage": None,
            "health": health,
            "status": status,
        }

    def get_cpu_info(self) -> dict:
        cpu_path = "/sys/devices/system/cpu"
        little = self._read_number(
            os.path.join(
                cpu_path,
                "cpu0/cpufreq/scaling_cur_freq",
            ),
            divisor=1000,
        )
        big = self._read_number(
            os.path.join(
                cpu_path,
                "cpu4/cpufreq/scaling_cur_freq",
            ),
            divisor=1000,
        )
        if big is None:
            big = self._read_number(
                os.path.join(
                    cpu_path,
                    "cpu6/cpufreq/scaling_cur_freq",
                ),
                divisor=1000,
            )
        return {
            "available": little is not None or big is not None,
            "speed": little,
            "little": little,
            "big": big,
            "load": None,
        }

    def get_gpu_info(self) -> dict:
        gpu_path = "/sys/class/kgsl/kgsl-3d0"
        model = self._read_text(os.path.join(gpu_path, "gpu_model"))
        clock = self._read_number(os.path.join(gpu_path, "clock_mhz"))
        try:
            with open(
                os.path.join(gpu_path, "gpu_busy_percentage"),
                "r",
                encoding="utf-8",
            ) as handle:
                load = float(handle.read().strip().replace("%", ""))
        except (OSError, ValueError):
            load = None

        raw_temperature = self._read_number(
            os.path.join(gpu_path, "temp")
        )
        temperature = (
            round(raw_temperature / 1000, 1)
            if raw_temperature is not None and raw_temperature > 1000
            else raw_temperature
        )
        return {
            "available": any(
                value is not None
                for value in (clock, load, temperature)
            )
            or model != "N/A",
            "model": model,
            "clock": clock,
            "load": load,
            "temp": temperature,
        }

    def get_ram_info(self) -> dict:
        total_kb = None
        available_kb = None
        try:
            with open(
                "/proc/meminfo",
                "r",
                encoding="utf-8",
            ) as handle:
                for line in handle:
                    if line.startswith("MemTotal:"):
                        total_kb = int(line.split()[1])
                    elif line.startswith("MemAvailable:"):
                        available_kb = int(line.split()[1])
        except (OSError, ValueError, IndexError):
            pass

        if total_kb is None or available_kb is None:
            return {
                "available": False,
                "used_mb": None,
                "total_mb": None,
                "percent": None,
            }

        used_kb = total_kb - available_kb
        percent = (
            round((used_kb / total_kb) * 100, 1)
            if total_kb > 0
            else None
        )
        return {
            "available": True,
            "used_mb": round(used_kb / 1024),
            "total_mb": round(total_kb / 1024),
            "percent": percent,
        }

    def get_thermal_info(self) -> dict:
        temperature = self._read_number(
            "/sys/class/thermal/thermal_zone0/temp",
            divisor=1000,
        )
        return {
            "available": temperature is not None,
            "temp": temperature,
            "source": "board",
        }

    def get_network_info(self) -> dict:
        network_path = self._get_network_path()
        if not network_path:
            return {"available": False}

        current_rx = self._read_number(
            os.path.join(network_path, "rx_bytes")
        )
        current_tx = self._read_number(
            os.path.join(network_path, "tx_bytes")
        )

        if current_rx is None or current_tx is None:
            return {"available": False}

        now = time.monotonic()
        if (
            self.is_first_network_sample
            or self.previous_network_time is None
        ):
            rx_speed = 0
            tx_speed = 0
            self.is_first_network_sample = False
        else:
            elapsed = max(now - self.previous_network_time, 0.001)
            rx_speed = max(
                0,
                round(
                    (current_rx - self.previous_rx) / 1024 / elapsed,
                    1,
                ),
            )
            tx_speed = max(
                0,
                round(
                    (current_tx - self.previous_tx) / 1024 / elapsed,
                    1,
                ),
            )

        self.previous_rx = current_rx
        self.previous_tx = current_tx
        self.previous_network_time = now

        rx_display = (
            f"{rx_speed / 1024:.2f} MB/s"
            if rx_speed > 1024
            else f"{rx_speed} KB/s"
        )
        tx_display = (
            f"{tx_speed / 1024:.2f} MB/s"
            if tx_speed > 1024
            else f"{tx_speed} KB/s"
        )
        return {
            "available": True,
            "rx_disp": rx_display,
            "tx_disp": tx_display,
        }

    def get_capabilities(self) -> dict[str, bool]:
        battery_path = "/sys/class/power_supply/battery"
        gpu_path = "/sys/class/kgsl/kgsl-3d0"
        battery_files = (
            os.path.join(battery_path, "temp"),
            os.path.join(battery_path, "current_now"),
            os.path.join(battery_path, "health"),
            os.path.join(battery_path, "status"),
        )
        gpu_files = (
            os.path.join(gpu_path, "gpu_model"),
            os.path.join(gpu_path, "clock_mhz"),
            os.path.join(gpu_path, "gpu_busy_percentage"),
            os.path.join(gpu_path, "temp"),
        )
        thermal_path = "/sys/class/thermal/thermal_zone0/temp"

        return {
            "terrain_cpu_frequency": self.is_supported(),
            "battery": any(
                os.path.isfile(path) and os.access(path, os.R_OK)
                for path in battery_files
            ),
            "cpu_frequency": self.is_supported(),
            "gpu": any(
                os.path.isfile(path) and os.access(path, os.R_OK)
                for path in gpu_files
            ),
            "ram": os.path.isfile("/proc/meminfo")
            and os.access("/proc/meminfo", os.R_OK),
            "thermal": os.path.isfile(thermal_path)
            and os.access(thermal_path, os.R_OK),
            "network": self._get_network_path() is not None,
        }
