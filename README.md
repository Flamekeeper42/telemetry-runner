# 🎛️ Telemetry Runner

**A live hardware diagnostic dashboard fused with a telemetry-generated ASCII runner game.**

Telemetry Runner reads Linux/Android kernel statistics including CPU, GPU, RAM,
battery, thermal, and network measurements. The game samples recent CPU-frequency
patterns and converts them into the spacing and appearance of obstacles.

The terrain is deterministic but difficult to predict during play: identical
telemetry windows produce identical terrain, while changes in the device's
physical workload can alter the road ahead.

**Your hardware helps build the level you play.**

> **Project status:** Experimental `v0.1` prototype, currently tested on a
> rooted Snapdragon Android phone using Termux:X11.

## Features

### Live diagnostic dashboard

The dashboard reads available measurements from native `/sys/` and `/proc/`
interfaces:

- **Battery:** temperature, current, health, and charging state
- **CPU:** core frequency and Little/Big cluster speeds
- **GPU:** model, clock, load, and temperature on supported Qualcomm Adreno devices
- **RAM:** used, available, and total memory
- **Thermals:** reported kernel thermal-zone temperature
- **Network:** Wi-Fi or mobile-data transfer rates

Unavailable measurements safely fall back to neutral display values.

### Telemetry-generated game engine

- **Hardware-generated terrain:** recent CPU-frequency samples determine obstacle
  gaps and shapes.
- **Deterministic transformation:** BLAKE2b converts each rolling telemetry window
  into stable terrain decisions.
- **Flicker-free interface:** the game is rendered using a Tkinter canvas.
- **Multi-step jumping:** a short ascending and descending jump arc controls
  obstacle avoidance.
- **Kernel-panic game over:** a custom ASCII crash screen displays the final score
  and current CPU frequency.
- **Live telemetry HUD:** shows the sampled clock frequency, score, and current
  obstacle gap.

## How terrain generation works

```text
Recent CPU-frequency samples
            ↓
Rolling eight-sample window
            ↓
BLAKE2b deterministic hashing
            ↓
Obstacle spacing and appearance
```

BLAKE2b is used as a deterministic mixing function, not for encryption or
security. No telemetry is transmitted.

## Controls

| Key | Action |
|---|---|
| `Space` | Jump |
| `Enter` | Restart after game over |
| `Q` | Quit |

## Screenshots

| Live hardware-generated terrain | Kernel-panic game over |
| :---: | :---: |
| ![Telemetry Runner displaying live Snapdragon diagnostics and CPU-generated terrain](docs/images/live-run.jpg) | ![Telemetry Runner kernel-panic game-over screen](docs/images/kernel-panic.jpg) |

## Current platform support

### Tested

- Rooted Snapdragon Android phone
- Termux
- Termux:X11
- Python 3
- Tkinter
- Qualcomm Adreno kernel interfaces

### Experimental

The CPU-frequency terrain generator may work on other Linux systems exposing
compatible `/sys/devices/system/cpu/` paths. GPU, battery, thermal, and network
interfaces vary between devices and are not yet provided through a portable
abstraction layer.

Cross-platform telemetry providers are planned.

## Running on rooted Android

Start the Termux:X11 server:

```bash
termux-x11 :0
```

Then, from another Termux session, run:

```bash
su -c "DISPLAY=:0 /data/data/com.termux/files/usr/bin/python /storage/emulated/0/Telemetry_Runner/telemetry_runner.py"
```

The exact Python executable, display value, storage path, and root command may
differ between Android configurations. See [How_to_run.md](How_to_run.md) for
the compact launch reference.

To run only the diagnostic dashboard:

```bash
su -c "DISPLAY=:0 /data/data/com.termux/files/usr/bin/python /storage/emulated/0/Telemetry_Runner/pure_diagnostic_dashboard.py"
```

## Privacy

Telemetry Runner reads measurements locally from the host device.

- No telemetry is transmitted.
- No network service or cloud connection is required.
- The current version does not persist telemetry after the program exits.
- Network statistics are used only to display transfer rates.

## Roadmap

- Versioned, named terrain saves
- Replay saved terrain before returning to live generation
- Three-lane mode driven by multiple telemetry channels
- Deterministic route-fairness checks
- Pluggable Android, Linux, and Windows telemetry providers
- Replay and synthetic providers for testing
- Modular separation of telemetry, terrain, game state, persistence, and UI

## The Mobile Forge

Telemetry Runner was developed primarily on a rooted Snapdragon Android
phone—the same device whose live telemetry generates the game terrain.

### Concept, direction, and integration

The project was conceived, directed, tested, and integrated by St John
Rutherford. St John Rutherford retained responsibility for the original
concept, architectural decisions, hardware testing, system integration,
verification, and final published implementation.

### AI-assisted development

Implementation, debugging, code refinement, and design discussions were
assisted at different stages by:

- **ChatGPT mobile** — GPT-5.6 Sol, medium reasoning
- **Google Gemini Flash**
- **Qwen 3.7 Plus** — accessed through the DeepSeek platform

AI-generated suggestions were reviewed, tested, selected, modified, and
integrated by the project author.

## License

Licensed under the [Apache License 2.0](LICENSE).

Copyright © 2026 St John Rutherford.

Unless required by applicable law or agreed to in writing, software distributed
under the License is provided on an **"AS IS" BASIS, WITHOUT WARRANTIES OR
CONDITIONS OF ANY KIND**, either express or implied. See the `LICENSE` file for
the specific language governing permissions and limitations.
