# 🎛️ Telemetry Runner

**A live hardware diagnostic dashboard fused with a telemetry-generated ASCII runner game.**

Telemetry Runner reads locally available device and runtime signals and converts
their recent pattern into the spacing and appearance of obstacles. On the
original Snapdragon device, terrain is driven by readable CPU-frequency sysfs
data. A basic mode provides a reduced non-root path using capability-probed
memory, system-load, runtime, network, and optional Termux:API battery
information.

The terrain is deterministic but difficult to predict during play: identical
telemetry windows produce identical terrain, while changes in the device's
physical workload can alter the road ahead.

**Your hardware helps build the level you play.**

> **Project status:** Experimental alpha. Snapdragon sysfs operation has been
> tested using Termux:X11. Non-root basic mode has passed its headless suite and
> a physical Termux play test. Device interfaces vary, so further device
> coverage is still needed.

## Features

### Live diagnostic dashboard

The dashboard displays only measurements exposed by the selected provider:

- **Battery:** temperature, current, health, and charging state
- **CPU:** core frequency and Little/Big cluster speeds
- **GPU:** model, clock, load, and temperature on supported Qualcomm Adreno devices
- **RAM:** used, available, and total memory
- **Thermals:** reported kernel thermal-zone temperature
- **Network:** Wi-Fi or mobile-data transfer rates

Unavailable measurements are labelled `Unavailable`; they are not replaced
with invented neutral values.

### Telemetry-generated game engine

- **Sysfs terrain:** recent CPU-frequency samples determine obstacle gaps and
  shapes whenever compatible Android sysfs nodes are readable.
- **Basic terrain:** available non-root signals and local process-runtime timing
  produce a reduced terrain signal when protected hardware interfaces cannot be
  read.
- **Deterministic transformation:** BLAKE2b converts each rolling telemetry window
  into stable terrain decisions.
- **Flicker-free interface:** the game is rendered using a Tkinter canvas.
- **Multi-step jumping:** a short ascending and descending jump arc controls
  obstacle avoidance.
- **Kernel-panic game over:** a custom ASCII crash screen displays the final
  score and final terrain signal.
- **Live telemetry HUD:** shows the current terrain signal, score, and obstacle
  gap.

## How terrain generation works

```text
Recent provider signal samples
            ↓
Rolling eight-sample window
            ↓
BLAKE2b deterministic hashing
            ↓
Obstacle spacing and appearance
```

BLAKE2b is used as a deterministic mixing function, not for encryption or
security. Each provider reports the source of its terrain signal. No telemetry
is transmitted.

## Telemetry modes

The modular entry point accepts three modes:

| Mode | Behaviour |
|---|---|
| `auto` | Uses CPU-frequency sysfs telemetry when readable; otherwise selects basic mode |
| `sysfs` | Forces the detailed Android/Snapdragon sysfs provider |
| `basic` | Uses only conservative non-root and optional Termux:API sources |
| `root` | Compatibility alias for `sysfs` |

Inspect selection and capabilities without opening Tkinter:

```bash
python app.py --probe
python app.py --telemetry basic --probe
```

## Controls

| Key | Action |
|---|---|
| `Space` | Jump |
| `Enter` | Restart after game over |
| `Q` | Quit |

## Screenshots

### Original Snapdragon prototype

| Live hardware-generated terrain | Kernel-panic game over |
| :---: | :---: |
| ![Telemetry Runner displaying live Snapdragon diagnostics and CPU-generated terrain](docs/images/live-run.jpg) | ![Telemetry Runner kernel-panic game-over screen](docs/images/kernel-panic.jpg) |

### Non-root provider comparison

| Basic mode | Automatically discovered Android sysfs mode |
| :---: | :---: |
| ![Non-root basic mode using Termux API battery data, RAM telemetry, and a runtime terrain signal](docs/images/non-root-android-basic.jpg) | ![Non-root Android sysfs mode using live CPU, GPU, RAM, and thermal telemetry](docs/images/non-root-android-sysfs.jpg) |

Basic mode uses Termux:API battery information, accessible RAM measurements,
and a capability-probed runtime terrain signal. On the tested phone, auto mode
discovered readable Android sysfs interfaces without `su` and drove terrain
from live CPU-frequency samples.

## Current platform support

### Tested

- Rooted Snapdragon Android phone
- Non-root basic mode on a physical Snapdragon/Termux device
- Termux
- Termux:X11
- Python 3
- Tkinter
- Qualcomm Adreno kernel interfaces

### Experimental

Basic mode runs without root. It probes `/proc` rather than assuming that
Android exposes it, uses Python process-runtime timing as its minimum fallback
signal, and can optionally read battery information through Termux:API. Missing
measurements remain unavailable.

Auto mode is capability-based rather than privilege-based. Some non-root
devices expose CPU, GPU, or thermal sysfs measurements; those devices can use
the detailed provider without claiming that the process itself has root access.

Windows currently enters basic mode but has not yet received a dedicated
Windows telemetry provider.

## Running without root

Start Termux:X11, then run the modular entry point without `su`:

```bash
DISPLAY=:0 python app.py --telemetry basic
```

For optional battery information, install the
[Termux:API companion app](https://github.com/termux/termux-api) from the same
distribution source as Termux, then install its command package:

```bash
pkg install termux-api
```

Termux and its companion app must come from the same source so their signatures
match. Basic mode still runs when Termux:API is absent or unavailable.

The exact Python executable, display value, storage path, and Termux:X11 setup
can vary by device.

## Running detailed sysfs mode with root

Start the Termux:X11 server:

```bash
termux-x11 :0
```

Then, from another Termux session, run:

```bash
su -c "DISPLAY=:0 /data/data/com.termux/files/usr/bin/python /storage/emulated/0/Telemetry_Runner/app.py --telemetry sysfs"
```

The exact Python executable, display value, storage path, and root command may
differ between Android configurations. See [How_to_run.md](How_to_run.md) for
the compact launch reference.

To run only the diagnostic dashboard:

```bash
su -c "DISPLAY=:0 /data/data/com.termux/files/usr/bin/python /storage/emulated/0/Telemetry_Runner/pure_diagnostic_dashboard.py"
```

The original `telemetry_runner.py` remains available as the legacy monolithic
entry point while the modular runtime is validated.

## Privacy

Telemetry Runner reads measurements locally from the host device.

- No telemetry is transmitted.
- No network service or cloud connection is required.
- The current version does not persist telemetry after the program exits.
- Network statistics are used only to display transfer rates.
- Basic mode invokes `termux-battery-status` only when that optional command is
  installed; calls are bounded and cached.

## Roadmap

- Versioned, named terrain saves
- Replay saved terrain before returning to live generation
- Three-lane mode driven by multiple telemetry channels
- Deterministic route-fairness checks
- Dedicated Linux and Windows telemetry providers
- Replay and synthetic providers for testing
- Physical-device validation across rooted and non-root Termux configurations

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
- **OpenAI Codex** — modular runtime integration, non-root provider design,
  regression tests, and documentation

AI-generated suggestions were reviewed, tested, selected, modified, and
integrated by the project author.

## License

Licensed under the [Apache License 2.0](LICENSE).

Copyright © 2026 St John Rutherford.

Unless required by applicable law or agreed to in writing, software distributed
under the License is provided on an **"AS IS" BASIS, WITHOUT WARRANTIES OR
CONDITIONS OF ANY KIND**, either express or implied. See the `LICENSE` file for
the specific language governing permissions and limitations.
