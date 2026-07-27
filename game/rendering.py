"""Tkinter rendering for the hardware runner."""

import tkinter as tk

from .engine import COURSE_WIDTH, PLAYER_X


class GameRenderer:
    def __init__(self, parent_frame):
        self.frame = parent_frame

        self.title = tk.Label(
            self.frame,
            text="🎮 HARDWARE RUNNER",
            font=("Arial", 16, "bold"),
            bg="#121212",
            fg="#00FFFF",
        )
        self.title.pack(pady=5)

        self.canvas = tk.Canvas(
            self.frame,
            bg="#050505",
            highlightthickness=2,
            highlightbackground="#333333",
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.game_font = ("Courier", 12)
        self.hud_font = ("Courier", 10)
        self.width = COURSE_WIDTH
        self.char_width = 10
        self.canvas.config(width=self.width * self.char_width, height=220)

    def render(self, engine) -> None:
        self.canvas.delete("all")
        if engine.is_game_over:
            self._render_game_over(engine)
        else:
            self._render_game(engine)

    def _render_game(self, engine) -> None:
        sky_high = [" "] * self.width
        sky_low = [" "] * self.width
        ground = ["_"] * self.width

        for obstacle in engine.obstacles:
            for offset, character in enumerate(obstacle.char):
                position = obstacle.x + offset
                if 0 <= position < self.width:
                    ground[position] = character

        safe_player_x = min(PLAYER_X, self.width - 1)
        if engine.player_y == 2:
            sky_high[safe_player_x] = "♡"
        elif engine.player_y == 1:
            sky_low[safe_player_x] = "♡"
        else:
            ground[safe_player_x] = "♡"

        frame_text = (
            "".join(sky_high)
            + "\n"
            + "".join(sky_low)
            + "\n"
            + "".join(ground)
        )
        hud_text = (
            f"{engine.current_signal.label}: {engine.current_signal.display}"
            f" | SCR: {engine.score}"
            f" | GAP: {engine.obstacle_gap}"
            " | [SPACE] Jump"
        )

        self.canvas.create_text(
            10,
            10,
            text=frame_text,
            font=self.game_font,
            fill="#00FF00",
            anchor="nw",
        )
        self.canvas.create_text(
            10,
            100,
            text=hud_text,
            font=self.hud_font,
            fill="#AAAAAA",
            anchor="nw",
        )

    def _render_game_over(self, engine) -> None:
        game_over_text = (
            "  ██████╗ ██████╗  █████╗ ███████╗██╗  ██╗\n"
            " ██╔════╝ ██╔══██╗██╔══██╗██╔════╝██║  ██║\n"
            " ██║  ███╗██████╔╝███████║███████╗███████║\n"
            " ██║   ██║██╔══██╗██╔══██║╚════██║██╔══██║\n"
            " ╚██████╔╝██║  ██║██║  ██║███████║██║  ██║\n"
            "  ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝\n\n"
            "CRITICAL SYSTEM KERNEL PANIC\n"
            f"Final signal: {engine.current_signal.display}\n"
            f"Bypassed {engine.score} system walls.\n\n"
            "Press [ENTER] to reboot system..."
        )
        width = self.canvas.winfo_width() or (
            self.width * self.char_width
        )
        height = self.canvas.winfo_height() or 220
        self.canvas.create_text(
            width // 2,
            height // 2,
            text=game_over_text,
            font=("Courier", 9, "bold"),
            fill="#FF5555",
            anchor="center",
        )
