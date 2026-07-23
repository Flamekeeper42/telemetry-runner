# Copyright 2026 St John Rutherford
# SPDX-License-Identifier: Apache-2.0

import os
import hashlib
import time
import sys
import tkinter as tk
from collections import deque

# ==========================================
# 1. DIAGNOSTIC DASHBOARD (Tkinter GUI)
# ==========================================

class DiagnosticDashboard:
    def __init__(self, parent):
        self.parent = parent
        
        # Header Title
        self.title_label = tk.Label(
            parent, text="🎛️ SYSTEM DIAGNOSTICS", 
            font=("Arial", 16, "bold"), bg="#121212", fg="#00FF00"
        )
        self.title_label.pack(pady=10)

        # --- Battery Section ---
        self.battery_label = tk.Label(parent, text="Battery: Loading...", font=("Arial", 13), bg="#121212", fg="#FFFFFF")
        self.battery_label.pack(pady=5)
        self.bat_status_label = tk.Label(parent, text="Status: Loading...", font=("Arial", 12), bg="#121212", fg="#AAAAAA")
        self.bat_status_label.pack(pady=2)

        # --- CPU Section ---
        self.cpu_label = tk.Label(parent, text="CPU Core 0: Loading...", font=("Arial", 13), bg="#121212", fg="#FFFFFF")
        self.cpu_label.pack(pady=5)
        self.cpu_cluster_label = tk.Label(parent, text="Clusters: Loading...", font=("Arial", 12), bg="#121212", fg="#AAAAAA")
        self.cpu_cluster_label.pack(pady=2)

        # --- GPU Section ---
        self.gpu_model_label = tk.Label(parent, text="GPU: Loading...", font=("Arial", 13, "bold"), bg="#121212", fg="#FFAA00")
        self.gpu_model_label.pack(pady=5)
        self.gpu_stats_label = tk.Label(parent, text="GPU Stats: Loading...", font=("Arial", 12), bg="#121212", fg="#FFFFFF")
        self.gpu_stats_label.pack(pady=2)

        # --- RAM Section ---
        self.ram_label = tk.Label(parent, text="RAM: Loading...", font=("Arial", 13), bg="#121212", fg="#FFFFFF")
        self.ram_label.pack(pady=5)

        # --- Thermal Section ---
        self.thermal_label = tk.Label(parent, text="Thermal Zone: Loading...", font=("Arial", 13), bg="#121212", fg="#FF5555")
        self.thermal_label.pack(pady=5)

        # --- Network Section ---
        self.net_label = tk.Label(parent, text="Network: Loading...", font=("Arial", 13), bg="#121212", fg="#55FF55")
        self.net_label.pack(pady=5)

        self.prev_rx = 0
        self.prev_tx = 0
        self.is_first_run = True

        self.update_diagnostics()

    def read_sys_num(self, filepath, divisor=1):
        try:
            with open(filepath, "r") as f:
                val = float(f.read().strip())
                return round(val / divisor, 2)
        except Exception:
            return 0.0

    def read_sys_text(self, filepath):
        try:
            with open(filepath, "r") as f:
                return f.read().strip()
        except Exception:
            return "N/A"

    def get_network_interface(self):
        wlan_rx = "/sys/class/net/wlan0/statistics/rx_bytes"
        rmnet_rx = "/sys/class/net/rmnet_data0/statistics/rx_bytes"
        if os.path.exists(wlan_rx): return "/sys/class/net/wlan0/statistics/"
        elif os.path.exists(rmnet_rx): return "/sys/class/net/rmnet_data0/statistics/"
        return None

    def update_diagnostics(self):
        # 1. Battery
        bat_temp = self.read_sys_num("/sys/class/power_supply/battery/temp", divisor=10)
        bat_current = self.read_sys_num("/sys/class/power_supply/battery/current_now", divisor=1000)
        bat_health = self.read_sys_text("/sys/class/power_supply/battery/health")
        bat_status = self.read_sys_text("/sys/class/power_supply/battery/status")
        self.battery_label.config(text=f"🔋 Temp: {bat_temp}°C  |  Draw: {bat_current} mA")
        self.bat_status_label.config(text=f"Health: {bat_health}  |  State: {bat_status}")

        # 2. CPU
        cpu_speed = self.read_sys_num("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq", divisor=1000)
        cpu_little = self.read_sys_num("/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq", divisor=1000)
        cpu_big = self.read_sys_num("/sys/devices/system/cpu/cpu4/cpufreq/scaling_cur_freq", divisor=1000)
        if cpu_big == 0: cpu_big = self.read_sys_num("/sys/devices/system/cpu/cpu6/cpufreq/scaling_cur_freq", divisor=1000)
        self.cpu_label.config(text=f"⚡ CPU 0 Freq: {cpu_speed} MHz")
        self.cpu_cluster_label.config(text=f"Little (cpu0): {cpu_little} MHz  |  Big (cpu4+): {cpu_big} MHz")

        # 3. GPU
        gpu_base = "/sys/class/kgsl/kgsl-3d0/"
        gpu_model = self.read_sys_text(f"{gpu_base}gpu_model")
        gpu_clock = self.read_sys_num(f"{gpu_base}clock_mhz")
        try:
            with open(f"{gpu_base}gpu_busy_percentage", "r") as f:
                gpu_load = float(f.read().strip().replace('%', ''))
        except Exception: gpu_load = 0.0
        gpu_temp_raw = self.read_sys_num(f"{gpu_base}temp")
        gpu_temp = round(gpu_temp_raw / 1000, 1) if gpu_temp_raw > 1000 else gpu_temp_raw
        self.gpu_model_label.config(text=f"🎮 GPU: {gpu_model}")
        self.gpu_stats_label.config(text=f"⚡ {gpu_clock} MHz | 📊 {gpu_load}% Load | 🌡️ {gpu_temp}°C")

        # 4. RAM
        mem_total_kb, mem_avail_kb = 0, 0
        try:
            with open("/proc/meminfo", "r") as f:
                for line in f:
                    if line.startswith("MemTotal:"): mem_total_kb = int(line.split()[1])
                    elif line.startswith("MemAvailable:"): mem_avail_kb = int(line.split()[1])
        except Exception: pass
        mem_used_kb = mem_total_kb - mem_avail_kb
        ram_percent = round((mem_used_kb / mem_total_kb) * 100, 1) if mem_total_kb > 0 else 0
        self.ram_label.config(text=f"🧠 RAM: {round(mem_used_kb/1024)}MB / {round(mem_total_kb/1024)}MB ({ram_percent}% used)")

        # 5. Thermal
        therm_temp = self.read_sys_num("/sys/class/thermal/thermal_zone0/temp", divisor=1000)
        self.thermal_label.config(text=f"🌡️ Board Temp: {therm_temp}°C")

        # 6. Network
        net_path = self.get_network_interface()
        if net_path:
            curr_rx = self.read_sys_num(f"{net_path}rx_bytes")
            curr_tx = self.read_sys_num(f"{net_path}tx_bytes")
            if self.is_first_run:
                rx_speed, tx_speed = 0, 0
                self.is_first_run = False
            else:
                rx_speed = max(0, round((curr_rx - self.prev_rx) / 1024, 1))
                tx_speed = max(0, round((curr_tx - self.prev_tx) / 1024, 1))
            self.prev_rx, self.prev_tx = curr_rx, curr_tx
            rx_disp = f"{rx_speed/1024:.2f} MB/s" if rx_speed > 1024 else f"{rx_speed} KB/s"
            tx_disp = f"{tx_speed/1024:.2f} MB/s" if tx_speed > 1024 else f"{tx_speed} KB/s"
            self.net_label.config(text=f"📡 Wi-Fi/Data  ↓ {rx_disp}  |  ↑ {tx_disp}")
        else:
            self.net_label.config(text="📡 Network: Interface not found")

        # Loop every 1000ms
        self.parent.after(1000, self.update_diagnostics)


# ==========================================
# 2. HARDWARE GAME ENGINE (Tkinter Canvas)
# ==========================================

FRAME_INTERVAL = 0.06
SAMPLE_INTERVAL = 0.20
PLAYER_X = 6

def read_cpu_frequency() -> int:
    """Read true system CPU frequency."""
    try:
        freqs = []
        base_path = "/sys/devices/system/cpu"
        if os.path.exists(base_path):
            for d in os.listdir(base_path):
                if d.startswith("cpu") and d[3:].isdigit():
                    p = os.path.join(base_path, d, "cpufreq/scaling_cur_freq")
                    if os.path.exists(p):
                        with open(p, "r") as file:
                            freqs.append(int(file.read().strip()))
        return int(sum(freqs) / len(freqs)) if freqs else 2000000
    except Exception:
        return 2000000

def get_terrain_pulse(window: deque):
    if len(window) < window.maxlen: return 12, "^"
    pulse_shape = ",".join(map(str, window))
    digest_gap = hashlib.blake2b(pulse_shape.encode("utf-8"), digest_size=4, person=b"gap").digest()
    gap = 7 + (int.from_bytes(digest_gap, "big") % 14)
    digest_type = hashlib.blake2b(pulse_shape.encode("utf-8"), digest_size=4, person=b"type").digest()
    shapes = ["^", "/\\", "▲", "█"]
    shape = shapes[int.from_bytes(digest_type, "big") % len(shapes)]
    return gap, shape

class Obstacle:
    def __init__(self, x: int, char: str):
        self.x = x
        self.char = char
        self.width = len(char)
        self.counted = False

class HardwareGame:
    def __init__(self, parent, root_tk):
        self.root_tk = root_tk
        self.frame = tk.Frame(parent, bg="#121212")
        self.frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.title = tk.Label(self.frame, text="🎮 HARDWARE RUNNER", font=("Arial", 16, "bold"), bg="#121212", fg="#00FFFF")
        self.title.pack(pady=5)

        # Canvas for smooth ASCII rendering
        self.canvas = tk.Canvas(self.frame, bg="#050505", highlightthickness=2, highlightbackground="#333333")
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.game_font = ("Courier", 12)
        self.hud_font = ("Courier", 10)
        
        self.width = 60  # Fixed width for canvas rendering
        self.char_width = 10
        
        self.canvas.config(width=self.width * self.char_width, height=220)
        
        self.obstacles = []
        self.current_frequency = read_cpu_frequency()
        self.freq_window = deque(maxlen=8)
        self.obstacle_gap, self.obs_shape = 12, "^"
        self.distance_since_obstacle = 0
        
        self.player_y = 0
        self.jump_sequence = []
        self.score = 0
        
        self.last_sample = 0.0
        self.telemetry_log = []
        self.is_game_over = False
        
        # Bind keys
        self.root_tk.bind("<space>", self.handle_jump)
        self.root_tk.bind("q", self.handle_quit)
        self.root_tk.bind("<Return>", self.handle_restart)
        
        # Start game loop
        self.next_frame = time.monotonic()
        self.last_sample = time.monotonic()
        self.update_game()

    def handle_jump(self, event=None):
        if not self.is_game_over and self.player_y == 0:
            self.jump_sequence = [1, 2, 2, 1]

    def handle_quit(self, event=None):
        self.root_tk.quit()
        
    def handle_restart(self, event=None):
        if self.is_game_over:
            self.reset_game()

    def reset_game(self):
        self.obstacles = []
        self.freq_window.clear()
        self.obstacle_gap, self.obs_shape = 12, "^"
        self.distance_since_obstacle = 0
        self.player_y = 0
        self.jump_sequence = []
        self.score = 0
        self.telemetry_log = []
        self.is_game_over = False
        self.last_sample = time.monotonic()

    def update_game(self):
        now = time.monotonic()

        if not self.is_game_over:
            # Process System Telemetry Sampling Loop
            if now - self.last_sample >= SAMPLE_INTERVAL:
                self.current_frequency = read_cpu_frequency()
                self.freq_window.append(self.current_frequency)
                self.telemetry_log.append(self.current_frequency)
                self.obstacle_gap, self.obs_shape = get_terrain_pulse(self.freq_window)
                self.last_sample = now

            # Manage jumping movement
            if self.jump_sequence:
                self.player_y = self.jump_sequence.pop(0)
            else:
                self.player_y = 0

            # Move and update obstacles
            for obs in self.obstacles:
                obs.x -= 1
                if not obs.counted and obs.x + obs.width <= PLAYER_X:
                    obs.counted = True
                    self.score += 1
            
            self.obstacles = [obs for obs in self.obstacles if obs.x + obs.width > 0]
            self.distance_since_obstacle += 1

            if self.distance_since_obstacle >= self.obstacle_gap:
                self.obstacles.append(Obstacle(self.width, self.obs_shape))
                self.distance_since_obstacle = 0

            # Collision checking
            if self.player_y == 0:
                for obs in self.obstacles:
                    if obs.x <= PLAYER_X < obs.x + obs.width:
                        self.is_game_over = True
                        break

        # Render active game or game over screen
        if self.is_game_over:
            self.render_game_over()
        else:
            self.render_game()

        # Advance scheduled frame target
        self.next_frame += FRAME_INTERVAL

        # Calculate accurate sleep delta to prevent drift
        sleep_time = self.next_frame - time.monotonic()
        if sleep_time > 0:
            self.root_tk.after(int(sleep_time * 1000), self.update_game)
        else:
            # If we fall behind frame rate, resync next_frame to present time
            self.next_frame = time.monotonic()
            self.root_tk.after(1, self.update_game)

    def render_game(self):
        self.canvas.delete("all")
        
        sky_high = [" "] * self.width
        sky_low = [" "] * self.width
        ground = ["_"] * self.width

        for obs in self.obstacles:
            for i, char in enumerate(obs.char):
                idx = obs.x + i
                if 0 <= idx < self.width:
                    ground[idx] = char

        safe_player_x = min(PLAYER_X, self.width - 1)
        
        if self.player_y == 2:
            sky_high[safe_player_x] = "♡"
        elif self.player_y == 1:
            sky_low[safe_player_x] = "♡"
        else:
            ground[safe_player_x] = "♡"

        frame_str = "".join(sky_high) + "\n" + "".join(sky_low) + "\n" + "".join(ground)
        hud_str = f"CLK: {self.current_frequency/1000:.1f}MHz | SCR: {self.score} | GAP: {self.obstacle_gap} | [SPACE] Jump"

        self.canvas.create_text(10, 10, text=frame_str, font=self.game_font, fill="#00FF00", anchor="nw")
        self.canvas.create_text(10, 100, text=hud_str, font=self.hud_font, fill="#AAAAAA", anchor="nw")

    def render_game_over(self):
        self.canvas.delete("all")
        
        go_text = (
            "  ██████╗ ██████╗  █████╗ ███████╗██╗  ██╗\n"
            " ██╔════╝ ██╔══██╗██╔══██╗██╔════╝██║  ██║\n"
            " ██║  ███╗██████╔╝███████║███████╗███████║\n"
            " ██║   ██║██╔══██╗██╔══██║╚════██║██╔══██║\n"
            " ╚██████╔╝██║  ██║██║  ██║███████║██║  ██║\n"
            "  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝\n\n"
            f"CRITICAL SYSTEM KERNEL PANIC\n"
            f"Crash at: {self.current_frequency/1000:.1f} MHz\n"
            f"Bypassed {self.score} system walls.\n\n"
            "Press [ENTER] to reboot system..."
        )
        
        w = self.canvas.winfo_width() or (self.width * self.char_width)
        h = self.canvas.winfo_height() or 220
        self.canvas.create_text(w // 2, h // 2, text=go_text, font=("Courier", 9, "bold"), fill="#FF5555", anchor="center")

# ==========================================
# 3. MAIN APPLICATION RUNTIME
# ==========================================

if __name__ == "__main__":
    root = tk.Tk()
    root.title("🎛️ Telemetry Runner: Diagnostics & Hardware Game")
    root.geometry("650x900")
    root.configure(bg="#121212")
    
    # Main container frame
    main_frame = tk.Frame(root, bg="#121212")
    main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
    
    # 1. Initialize Diagnostic Dashboard
    dashboard = DiagnosticDashboard(main_frame)
    
    # Visual separator
    tk.Frame(main_frame, height=2, bg="#333333").pack(fill=tk.X, pady=15)
    
    # 2. Initialize Hardware Game
    game = HardwareGame(main_frame, root)
    
    # Start the Tkinter event loop
    root.mainloop()
