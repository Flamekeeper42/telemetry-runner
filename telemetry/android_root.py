"""Rooted Android telemetry for the original Snapdragon prototype."""

import os

from .base import TelemetryProvider


class AndroidRootTelemetry(TelemetryProvider):
    """Read the sysfs paths used by the rooted Snapdragon prototype."""

    mode_name = "ROOTED ANDROID"

    def __init__(self):
        self.previous_rx = 0.0
        self.previous_tx = 0.0
        self.is_first_network_sample = True

    @staticmethod
    def _read_number(filepath, divisor=1):
        try:
            with open(filepath, "r", encoding="utf-8") as handle:
                value = float(handle.read().strip())
            return round(value / divisor, 2)
        except (OSError, ValueError):
            return 0.0

    @staticmethod
    def _read_text(filepath):
        try:
            with open(filepath, "r", encoding="utf-8") as handle:
                return handle.read().strip()
        except OSError:
            return "N/A"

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

    def get_cpu_frequency(self) -> int:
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
            return (
                int(sum(frequencies) / len(frequencies))
                if frequencies
                else 2_000_000
            )
        except (OSError, ValueError):
            return 2_000_000

    def get_battery_info(self) -> dict:
        battery_path = "/sys/class/power_supply/battery"
        return {
            "temp": self._read_number(
                os.path.join(battery_path, "temp"),
                divisor=10,
            ),
            "current": self._read_number(
                os.path.join(battery_path, "current_now"),
                divisor=1000,
            ),
            "health": self._read_text(
                os.path.join(battery_path, "health")
            ),
            "status": self._read_text(
                os.path.join(battery_path, "status")
            ),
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
        if big == 0:
            big = self._read_number(
                os.path.join(
                    cpu_path,
                    "cpu6/cpufreq/scaling_cur_freq",
                ),
                divisor=1000,
            )
        return {"speed": little, "little": little, "big": big}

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
            load = 0.0

        raw_temperature = self._read_number(os.path.join(gpu_path, "temp"))
        temperature = (
            round(raw_temperature / 1000, 1)
            if raw_temperature > 1000
            else raw_temperature
        )
        return {
            "model": model,
            "clock": clock,
            "load": load,
            "temp": temperature,
        }

    def get_ram_info(self) -> dict:
        total_kb = 0
        available_kb = 0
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

        used_kb = total_kb - available_kb
        percent = (
            round((used_kb / total_kb) * 100, 1)
            if total_kb > 0
            else 0
        )
        return {
            "used_mb": round(used_kb / 1024),
            "total_mb": round(total_kb / 1024),
            "percent": percent,
        }

    def get_thermal_info(self) -> dict:
        return {
            "temp": self._read_number(
                "/sys/class/thermal/thermal_zone0/temp",
                divisor=1000,
            )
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

        if self.is_first_network_sample:
            rx_speed = 0
            tx_speed = 0
            self.is_first_network_sample = False
        else:
            rx_speed = max(
                0,
                round((current_rx - self.previous_rx) / 1024, 1),
            )
            tx_speed = max(
                0,
                round((current_tx - self.previous_tx) / 1024, 1),
            )

        self.previous_rx = current_rx
        self.previous_tx = current_tx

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
