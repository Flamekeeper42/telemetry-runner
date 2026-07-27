# Running Telemetry Runner on Android

Check provider selection without opening the graphical interface:

```bash
python app.py --probe
```

Start the Termux:X11 server:

```bash
termux-x11 :0
```

## Non-root basic mode

From another Termux session:

```bash
DISPLAY=:0 python app.py --telemetry basic
```

Termux:API is optional. If installed, it supplies battery information; the
game remains playable without it.

## Rooted Snapdragon mode

Run the modular dashboard and game using the original detailed provider:

```bash
su -c "DISPLAY=:0 /data/data/com.termux/files/usr/bin/python /storage/emulated/0/Telemetry_Runner/app.py --telemetry root"
```

The exact Python executable, display value, storage path, and root command may
differ between Android configurations.
