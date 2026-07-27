"""Tkinter diagnostic dashboard."""

import tkinter as tk


class DiagnosticDashboard:
    def __init__(self, parent, telemetry_provider):
        self.parent = parent
        self.telemetry = telemetry_provider

        self.title_label = tk.Label(
            parent,
            text="🎛️ SYSTEM DIAGNOSTICS",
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
        self.battery_label.config(
            text=(
                f"🔋 Temp: {battery['temp']}°C"
                f"  |  Draw: {battery['current']} mA"
            )
        )
        self.bat_status_label.config(
            text=(
                f"Health: {battery['health']}"
                f"  |  State: {battery['status']}"
            )
        )

        cpu = self.telemetry.get_cpu_info()
        self.cpu_label.config(text=f"⚡ CPU 0 Freq: {cpu['speed']} MHz")
        self.cpu_cluster_label.config(
            text=(
                f"Little (cpu0): {cpu['little']} MHz"
                f"  |  Big (cpu4+): {cpu['big']} MHz"
            )
        )

        gpu = self.telemetry.get_gpu_info()
        self.gpu_model_label.config(text=f"🎮 GPU: {gpu['model']}")
        self.gpu_stats_label.config(
            text=(
                f"⚡ {gpu['clock']} MHz"
                f" | 📊 {gpu['load']}% Load"
                f" | 🌡️ {gpu['temp']}°C"
            )
        )

        ram = self.telemetry.get_ram_info()
        self.ram_label.config(
            text=(
                f"🧠 RAM: {ram['used_mb']}MB / {ram['total_mb']}MB"
                f" ({ram['percent']}% used)"
            )
        )

        thermal = self.telemetry.get_thermal_info()
        self.thermal_label.config(
            text=f"🌡️ Board Temp: {thermal['temp']}°C"
        )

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
