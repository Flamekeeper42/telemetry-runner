import json
import subprocess
import unittest
from unittest.mock import patch

from telemetry.android_sysfs import AndroidSysfsTelemetry
from telemetry.basic import BasicTelemetry
from telemetry.select import create_telemetry_provider


class BasicTelemetryTests(unittest.TestCase):
    @patch("telemetry.basic.shutil.which", return_value=None)
    def test_basic_signal_has_explicit_sources(self, _which):
        provider = BasicTelemetry()

        with (
            patch.object(
                provider,
                "_read_meminfo",
                return_value={
                    "MemTotal": 8_000_000,
                    "MemAvailable": 4_000_000,
                },
            ),
            patch.object(
                provider,
                "_get_load_average",
                return_value=(0.5, 0.4, 0.3),
            ),
            patch(
                "telemetry.basic.time.process_time_ns",
                return_value=123_456_000,
            ),
        ):
            first = provider.get_terrain_signal()
            second = provider.get_terrain_signal()

        self.assertEqual(first, second)
        self.assertIn("memory-available", first.sources)
        self.assertIn("system-load", first.sources)
        self.assertIn("process-runtime", first.sources)

    @patch(
        "telemetry.basic.shutil.which",
        return_value="/data/data/com.termux/termux-battery-status",
    )
    @patch("telemetry.basic.subprocess.run")
    def test_termux_battery_current_is_converted_to_milliamps(
        self,
        run,
        _which,
    ):
        run.return_value = subprocess.CompletedProcess(
            args=["termux-battery-status"],
            returncode=0,
            stdout=json.dumps(
                {
                    "temperature": 31.5,
                    "current": -820_000,
                    "percentage": 85,
                    "health": "GOOD",
                    "status": "DISCHARGING",
                }
            ),
            stderr="",
        )
        provider = BasicTelemetry()

        battery = provider.get_battery_info()

        self.assertTrue(battery["available"])
        self.assertEqual(battery["current"], -820.0)
        self.assertEqual(battery["percentage"], 85)

    @patch(
        "telemetry.basic.shutil.which",
        return_value="/data/data/com.termux/termux-battery-status",
    )
    @patch("telemetry.basic.subprocess.run")
    def test_failed_termux_api_call_is_throttled(self, run, _which):
        run.side_effect = subprocess.TimeoutExpired(
            cmd="termux-battery-status",
            timeout=2.0,
        )
        provider = BasicTelemetry()

        self.assertFalse(provider.get_battery_info()["available"])
        self.assertFalse(provider.get_battery_info()["available"])

        self.assertEqual(run.call_count, 1)


class ProviderSelectionTests(unittest.TestCase):
    @patch.object(AndroidSysfsTelemetry, "is_supported", return_value=False)
    def test_auto_falls_back_to_basic(self, _supported):
        provider = create_telemetry_provider("auto")
        self.assertIsInstance(provider, BasicTelemetry)

    @patch.object(AndroidSysfsTelemetry, "is_supported", return_value=True)
    def test_auto_selects_sysfs_when_frequency_is_readable(
        self,
        _supported,
    ):
        provider = create_telemetry_provider("auto")
        self.assertIsInstance(provider, AndroidSysfsTelemetry)

    def test_forced_basic_never_requires_root(self):
        provider = create_telemetry_provider("basic")
        self.assertIsInstance(provider, BasicTelemetry)

    def test_root_alias_selects_sysfs_provider(self):
        provider = create_telemetry_provider("root")
        self.assertIsInstance(provider, AndroidSysfsTelemetry)

    def test_sysfs_mode_does_not_fabricate_missing_frequency(self):
        provider = AndroidSysfsTelemetry()
        with patch.object(
            provider,
            "get_cpu_frequency",
            return_value=None,
        ):
            with self.assertRaisesRegex(
                RuntimeError,
                "could not read CPU-frequency",
            ):
                provider.get_terrain_signal()


if __name__ == "__main__":
    unittest.main()
