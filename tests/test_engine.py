import unittest

from game.engine import HardwareGameEngine, SAMPLE_INTERVAL
from telemetry.base import TerrainSignal


class FakeTelemetry:
    mode_name = "FAKE"

    def __init__(self):
        self.value = 100

    def get_terrain_signal(self):
        self.value += 1
        return TerrainSignal(
            value=self.value,
            label="TEST",
            display=str(self.value),
            sources=("test",),
        )


class HardwareGameEngineTests(unittest.TestCase):
    def test_engine_collects_bounded_signal_window(self):
        engine = HardwareGameEngine(FakeTelemetry())

        for _ in range(10):
            engine.last_sample -= SAMPLE_INTERVAL + 0.01
            engine.update()

        self.assertEqual(len(engine.signal_window), 8)
        self.assertEqual(
            engine.signal_window[-1],
            engine.current_signal.value,
        )

    def test_jump_starts_only_from_ground(self):
        engine = HardwareGameEngine(FakeTelemetry())

        engine.handle_jump()
        engine.update()
        self.assertEqual(engine.player_y, 1)

        engine.handle_jump()
        self.assertEqual(engine.jump_sequence, [2, 2, 1])


if __name__ == "__main__":
    unittest.main()
