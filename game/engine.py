"""State and update logic for the hardware runner."""

import time
from collections import deque

from .terrain import Obstacle, get_terrain_pulse

FRAME_INTERVAL = 0.06
SAMPLE_INTERVAL = 0.20
PLAYER_X = 6
COURSE_WIDTH = 60


class HardwareGameEngine:
    def __init__(self, telemetry_provider):
        self.telemetry = telemetry_provider
        self.reset_game()

    def reset_game(self) -> None:
        self.obstacles = []
        self.signal_window = deque(maxlen=8)
        self.obstacle_gap, self.obs_shape = 12, "^"
        self.distance_since_obstacle = 0
        self.player_y = 0
        self.jump_sequence = []
        self.score = 0
        self.is_game_over = False

        self.current_signal = self.telemetry.get_terrain_signal()
        self.signal_window.append(self.current_signal.value)
        self.last_sample = time.monotonic()
        self.next_frame = time.monotonic()

    def handle_jump(self) -> None:
        if not self.is_game_over and self.player_y == 0:
            self.jump_sequence = [1, 2, 2, 1]

    def update(self) -> None:
        if self.is_game_over:
            return

        now = time.monotonic()
        if now - self.last_sample >= SAMPLE_INTERVAL:
            self.current_signal = self.telemetry.get_terrain_signal()
            self.signal_window.append(self.current_signal.value)
            self.obstacle_gap, self.obs_shape = get_terrain_pulse(
                self.signal_window
            )
            self.last_sample = now

        if self.jump_sequence:
            self.player_y = self.jump_sequence.pop(0)
        else:
            self.player_y = 0

        for obstacle in self.obstacles:
            obstacle.x -= 1
            if (
                not obstacle.counted
                and obstacle.x + obstacle.width <= PLAYER_X
            ):
                obstacle.counted = True
                self.score += 1

        self.obstacles = [
            obstacle
            for obstacle in self.obstacles
            if obstacle.x + obstacle.width > 0
        ]
        self.distance_since_obstacle += 1

        if self.distance_since_obstacle >= self.obstacle_gap:
            self.obstacles.append(Obstacle(COURSE_WIDTH, self.obs_shape))
            self.distance_since_obstacle = 0

        if self.player_y == 0:
            for obstacle in self.obstacles:
                if obstacle.x <= PLAYER_X < obstacle.x + obstacle.width:
                    self.is_game_over = True
                    break

        self.next_frame += FRAME_INTERVAL
