# Running Telemetry Runner on rooted Android

Start the Termux:X11 server:

```bash
termux-x11 :0
```

From another Termux session, run the combined diagnostic dashboard and game:

```bash
su -c "DISPLAY=:0 /data/data/com.termux/files/usr/bin/python /storage/emulated/0/Telemetry_Runner/telemetry_runner.py"
```

The exact Python executable, display value, storage path, and root command may
differ between Android configurations.
