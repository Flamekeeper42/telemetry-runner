"""Tkinter diagnostic dashboard."""

import tkinter as tk


class DiagnosticDashboard:
    def __init__(self, parent, telemetry_provider):
        self.parent = parent
        self.telemetry = telemetry_provider

        self.title_label = tk.Label(
            parent,
            text=f"🎛️ SYSTEM DIAGNOSTICS · {self.telemetry.mode_name}",
            font=("Arial", 16, "bold"),
            bg="#121212",
            fg="#00FF00",
        )
        self.title_label.pack(pady=10)

        self.battery_label = tk.Label(
            parent,
            text="Battery: Loading...",
            font=("Arial", 13),
            bg="#121212",
            fg="#FFFFFF",
        )
        self.battery_label.pack(pady=5)
        self.bat_status_label = tk.Label(
            parent,
            text="Status: Loading...",
            font=("Arial", 12),
            bg="#121212",
            fg="#AAAAAA",
        )
        self.bat_status_label.pack(pady=2)

        self.cpu_label = tk.Label(
            parent,
            text="CPU Core 0: Loading...",
            font=("Arial", 13),
            bg="#121212",
            fg="#FFFFFF",
        )
        self.cpu_label.pack(pady=5)
        self.cpu_cluster_label = tk.Label(
            parent,
            text="Clusters: Loading...",
            font=("Arial", 12),
            bg="#121212",
            fg="#AAAAAA",
        )
        self.cpu_cluster_label.pack(pady=2)

        self.gpu_model_label = tk.Label(
            parent,
            text="GPU: Loading...",
            font=("Arial", 13, "bold"),
            bg="#121212",
            fg="#FFAA00",
        )
        self.gpu_model_label.pack(pady=5)
        self.gpu_stats_label = tk.Label(
            parent,
            text="GPU Stats: Loading...",
            font=("Arial", 12),
            bg="#121212",
            fg="#FFFFFF",
        )
        self.gpu_stats_label.pack(pady=2)

        self.ram_label = tk.Label(
            parent,
            text="RAM: Loading...",
            font=("Arial", 13),
            bg="#121212",
            fg="#FFFFFF",
        )
        self.ram_label.pack(pady=5)

        self.thermal_label = tk.Label(
            parent,
            text="Thermal Zone: Loading...",
            font=("Arial", 13),
            bg="#121212",
            fg="#FF5555",
        )
        self.thermal_label.pack(pady=5)

        self.net_label = tk.Label(
            parent,
            text="Network: Loading...",
            font=("Arial", 13),
            bg="#121212",
            fg="#55FF55",
        )
        self.net_label.pack(pady=5)

        self.update_diagnostics()

    def update_diagnostics(self) -> None:
        battery = self.telemetry.get_battery_info()
        if battery.get("available", True):
            percentage = battery.get("percentage")
            percentage_text = (
                f"{percentage}%  |  " if percentage is not None else ""
            )
            temperature = self._measurement(battery.get("temp"), "°C")
            current = self._measurement(battery.get("current"), " mA")
            self.battery_label.config(
                text=(
                    f"🔋 {percentage_text}Temp: {temperature}"
                    f"  |  Draw: {current}"
                )
            )
            self.bat_status_label.config(
                text=(
                    f"Health: {battery['health']}"
                    f"  |  State: {battery['status']}"
                )
            )
        else:
            self.battery_label.config(text="🔋 Battery: Unavailable")
            self.bat_status_label.config(
                text="No battery source is available in the selected mode"
            )

        cpu = self.telemetry.get_cpu_info()
        if cpu.get("speed") is not None:
            self.cpu_label.config(
                text=f"⚡ CPU 0 Freq: {cpu['speed']} MHz"
            )
            self.cpu_cluster_label.config(
                text=(
                    f"Little (cpu0): {cpu['little']} MHz"
                    f"  |  Big (cpu4+): {cpu['big']} MHz"
                )
            )
        elif cpu.get("load") is not None:
            self.cpu_label.config(
                text=f"⚡ System load (1m): {cpu['load']}"
            )
            self.cpu_cluster_label.config(
                text="CPU frequency: Unavailable without compatible access"
            )
        else:
            self.cpu_label.config(text="⚡ CPU telemetry: Unavailable")
            self.cpu_cluster_label.config(text="")

        gpu = self.telemetry.get_gpu_info()
        if gpu.get("available", True):
            self.gpu_model_label.config(text=f"🎮 GPU: {gpu['model']}")
            clock = self._measurement(gpu.get("clock"), " MHz")
            load = self._measurement(gpu.get("load"), "%")
            temperature = self._measurement(gpu.get("temp"), "°C")
            self.gpu_stats_label.config(
                text=(
                    f"⚡ {clock}"
                    f" | 📊 {load} Load"
                    f" | 🌡️ {temperature}"
                )
            )
        else:
            self.gpu_model_label.config(text="🎮 GPU: Unavailable")
            self.gpu_stats_label.config(
                text="Compatible rooted Qualcomm interface not detected"
            )

        ram = self.telemetry.get_ram_info()
        if ram.get("available", True):
            self.ram_label.config(
                text=(
                    f"🧠 RAM: {ram['used_mb']}MB / {ram['total_mb']}MB"
                    f" ({ram['percent']}% used)"
                )
            )
        else:
            self.ram_label.config(text="🧠 RAM: Unavailable")

        thermal = self.telemetry.get_thermal_info()
        if thermal.get("temp") is not None:
            source = thermal.get("source", "board").title()
            self.thermal_label.config(
                text=f"🌡️ {source} Temp: {thermal['temp']}°C"
            )
        else:
            self.thermal_label.config(text="🌡️ Thermal: Unavailable")

        network = self.telemetry.get_network_info()
        if network["available"]:
            self.net_label.config(
                text=(
                    f"📡 Wi-Fi/Data  ↓ {network['rx_disp']}"
                    f"  |  ↑ {network['tx_disp']}"
                )
            )
        else:
            self.net_label.config(text="📡 Network: Interface not found")

        self.parent.after(1000, self.update_diagnostics)

    @staticmethod
    def _measurement(value, suffix):
        return "N/A" if value is None else f"{value}{suffix}"
