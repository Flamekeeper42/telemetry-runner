"""Deterministic terrain generation from a rolling telemetry window."""

import hashlib
from collections import deque


def get_terrain_pulse(window: deque) -> tuple[int, str]:
    if len(window) < window.maxlen:
        return 12, "^"

    pulse_shape = ",".join(map(str, window))

    gap_digest = hashlib.blake2b(
        pulse_shape.encode("utf-8"),
        digest_size=4,
        person=b"gap",
    ).digest()
    gap = 7 + (int.from_bytes(gap_digest, "big") % 14)

    type_digest = hashlib.blake2b(
        pulse_shape.encode("utf-8"),
        digest_size=4,
        person=b"type",
    ).digest()
    shapes = ["^", "/\\", "▲", "█"]
    shape = shapes[int.from_bytes(type_digest, "big") % len(shapes)]

    return gap, shape


class Obstacle:
    def __init__(self, x: int, char: str):
        self.x = x
        self.char = char
        self.width = len(char)
        self.counted = False
