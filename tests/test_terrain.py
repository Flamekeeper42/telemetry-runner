import unittest
from collections import deque

from game.terrain import get_terrain_pulse


class TerrainTests(unittest.TestCase):
    def test_incomplete_window_uses_starting_terrain(self):
        window = deque([1, 2, 3], maxlen=8)
        self.assertEqual(get_terrain_pulse(window), (12, "^"))

    def test_identical_windows_generate_identical_terrain(self):
        first = deque(range(8), maxlen=8)
        second = deque(range(8), maxlen=8)
        self.assertEqual(
            get_terrain_pulse(first),
            get_terrain_pulse(second),
        )


if __name__ == "__main__":
    unittest.main()
