# Copyright 2026 St John Rutherford
# SPDX-License-Identifier: Apache-2.0

import tkinter as tk
import os

class DiagnosticDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("🎛️ Root Hardware Monitor")
        # Increased height again to fit the GPU section
        self.root.geometry("450x750") 
        self.root.configure(bg="#121212")

        # Header Title
        self.title_label = tk.Label(
            root, text="SYSTEM DIAGNOSTICS", 
            font=("Arial", 16, "bold"), bg="#121212", fg="#00FF00"
        )
        self.title_label.pack(pady=10)

        # --- Battery Section ---
        self.battery_label = tk.Label(
            root, text="Battery: Loading...", 
            font=("Arial", 13), bg="#121212", fg="#FFFFFF"
        )
        self.battery_label.pack(pady=5)

        self.bat_status_label = tk.Label(
            root, text="Status: Loading...", 
            font=("Arial", 12), bg="#121212", fg="#AAAAAA"
        )
        self.bat_status_label.pack(pady=2)

        # --- CPU Section ---
        self.cpu_label = tk.Label(
            root, text="CPU Core 0: Loading...", 
            font=("Arial", 13), bg="#121212", fg="#FFFFFF"
        )
        self.cpu_label.pack(pady=5)

        self.cpu_cluster_label = tk.Label(
            root, text="Clusters: Loading...", 
            font=("Arial", 12), bg="#121212", fg="#AAAAAA"
        )
        self.cpu_cluster_label.pack(pady=2)

        # --- GPU Section (NEW!) ---
        self.gpu_model_label = tk.Label(
            root, text="GPU: Loading...", 
            font=("Arial", 13, "bold"), bg="#121212", fg="#FFAA00" # Orange for GPU
        )
        self.gpu_model_label.pack(pady=5)

        self.gpu_stats_label = tk.Label(
            root, text="GPU Stats: Loading...", 
            font=("Arial", 12), bg="#121212", fg="#FFFFFF"
        )
        self.gpu_stats_label.pack(pady=2)

        # --- RAM Section ---
        self.ram_label = tk.Label(
            root, text="RAM: Loading...", 
            font=("Arial", 13), bg="#121212", fg="#FFFFFF"
        )
        self.ram_label.pack(pady=5)

        # --- Thermal Section ---
        self.thermal_label = tk.Label(
            root, text="Thermal Zone: Loading...", 
            font=("Arial", 13), bg="#121212", fg="#FF5555"
        )
        self.thermal_label.pack(pady=5)

        # --- Network Section ---
        self.net_label = tk.Label(
            root, text="Network: Loading...", 
            font=("Arial", 13), bg="#121212", fg="#55FF55"
        )
        self.net_label.pack(pady=5)

        # Variables for Network Speed Delta Calculation
        self.prev_rx = 0
        self.prev_tx = 0
        self.is_first_run = True

        # Start the automatic loop update
        self.update_diagnostics()

    def read_sys_num(self, filepath, divisor=1):
        """Helper to safely read numeric Linux kernel files"""
        try:
            with open(filepath, "r") as f:
                val = float(f.read().strip())
                return round(val / divisor, 2)
        except Exception:
            return 0

    def read_sys_text(self, filepath):
        """Helper to safely read raw text Linux kernel files"""
        try:
            with open(filepath, "r") as f:
                return f.read().strip()
        except Exception:
            return "N/A"

    def get_network_interface(self):
        """Checks for Wi-Fi or Mobile Data interface paths"""
        wlan_rx = "/sys/class/net/wlan0/statistics/rx_bytes"
        rmnet_rx = "/sys/class/net/rmnet_data0/statistics/rx_bytes"
        
        if os.path.exists(wlan_rx):
            return "/sys/class/net/wlan0/statistics/"
        elif os.path.exists(rmnet_rx):
            return "/sys/class/net/rmnet_data0/statistics/"
        return None

    def update_diagnostics(self):
        """Reads kernel statistics and refreshes the Tkinter screen"""
        
        # 1. Battery Telemetry
        bat_temp = self.read_sys_num("/sys/class/power_supply/battery/temp", divisor=10)
        bat_current = self.read_sys_num("/sys/class/power_supply/battery/current_now", divisor=1000)
        bat_health = self.read_sys_text("/sys/class/power_supply/battery/health")
        bat_status = self.read_sys_text("/sys/class/power_supply/battery/status")

        self.battery_label.config(text=f"🔋 Temp: {bat_temp}°C  |  Draw: {bat_current} mA")
        self.bat_status_label.config(text=f"Health: {bat_health}  |  State: {bat_status}")

        # 2. CPU Telemetry
        cpu_speed = self.read_sys_num("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq", divisor=1000)
        cpu_little = self.read_sys_num("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq", divisor=1000)
        cpu_big = self.read_sys_num("/sys/devices/system/cpu/cpu4/cpufreq/scaling_cur_freq", divisor=1000)
        if cpu_big == 0: 
            cpu_big = self.read_sys_num("/sys/devices/system/cpu/cpu6/cpufreq/scaling_cur_freq", divisor=1000)

        self.cpu_label.config(text=f"⚡ CPU 0 Freq: {cpu_speed} MHz")
        self.cpu_cluster_label.config(text=f"Little (cpu0): {cpu_little} MHz  |  Big (cpu4+): {cpu_big} MHz")

        # 3. GPU Telemetry (Qualcomm Adreno)
        gpu_base = "/sys/class/kgsl/kgsl-3d0/"
        
        gpu_model = self.read_sys_text(f"{gpu_base}gpu_model")
        gpu_clock = self.read_sys_num(f"{gpu_base}clock_mhz") # Already in MHz!
        
        # Custom parser for GPU load because it sometimes includes a '%' sign
        try:
            with open(f"{gpu_base}gpu_busy_percentage", "r") as f:
                raw_load = f.read().strip().replace('%', '')
                gpu_load = float(raw_load)
        except Exception:
            gpu_load = 0.0

        # GPU Temp (Sometimes in Celsius, sometimes millidegrees. Auto-adjusts)
        gpu_temp_raw = self.read_sys_num(f"{gpu_base}temp")
        gpu_temp = round(gpu_temp_raw / 1000, 1) if gpu_temp_raw > 1000 else gpu_temp_raw

        self.gpu_model_label.config(text=f"🎮 GPU: {gpu_model}")
        self.gpu_stats_label.config(text=f"⚡ {gpu_clock} MHz | 📊 {gpu_load}% Load | 🌡️ {gpu_temp}°C")

        # 4. RAM / Memory Allocation
        mem_total_kb = 0
        mem_avail_kb = 0
        try:
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    if line.startswith("MemTotal:"):
                        mem_total_kb = int(line.split()[1])
                    elif line.startswith("MemAvailable:"):
                        mem_avail_kb = int(line.split()[1])
        except Exception:
            pass

        mem_used_kb = mem_total_kb - mem_avail_kb
        ram_percent = round((mem_used_kb / mem_total_kb) * 100, 1) if mem_total_kb > 0 else 0
        ram_used_mb = round(mem_used_kb / 1024, 0)
        ram_total_mb = round(mem_total_kb / 1024, 0)

        self.ram_label.config(text=f"🧠 RAM: {ram_used_mb}MB / {ram_total_mb}MB ({ram_percent}% used)")

        # 5. Thermal Telemetry
        therm_temp = self.read_sys_num("/sys/class/thermal/thermal_zone0/temp", divisor=1000)
        self.thermal_label.config(text=f"🌡️ Board Temp: {therm_temp}°C")

        # 6. Network Data Speeds
        net_path = self.get_network_interface()
        if net_path:
            curr_rx = self.read_sys_num(f"{net_path}rx_bytes")
            curr_tx = self.read_sys_num(f"{net_path}tx_bytes")

            if self.is_first_run:
                rx_speed = 0
                tx_speed = 0
                self.is_first_run = False
            else:
                rx_speed = max(0, round((curr_rx - self.prev_rx) / 1024, 1))
                tx_speed = max(0, round((curr_tx - self.prev_tx) / 1024, 1))

            self.prev_rx = curr_rx
            self.prev_tx = curr_tx
            
            rx_display = f"{rx_speed/1024:.2f} MB/s" if rx_speed > 1024 else f"{rx_speed} KB/s"
            tx_display = f"{tx_speed/1024:.2f} MB/s" if tx_speed > 1024 else f"{tx_speed} KB/s"

            self.net_label.config(text=f"📡 Wi-Fi/Data  ↓ {rx_display}  |  ↑ {tx_display}")
        else:
            self.net_label.config(text="📡 Network: Interface not found")

        # Loop every 1000ms (1 second)
        self.root.after(1000, self.update_diagnostics)

if __name__ == "__main__":
    root = tk.Tk()
    app = DiagnosticDashboard(root)
    root.mainloop()
