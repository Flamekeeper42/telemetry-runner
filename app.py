"""Telemetry Runner application entry point."""

import time
import tkinter as tk

from dashboard import DiagnosticDashboard
from game.engine import HardwareGameEngine
from game.rendering import GameRenderer
from telemetry.android_root import AndroidRootTelemetry


def main() -> None:
    telemetry = AndroidRootTelemetry()

    root = tk.Tk()
    root.title("🎛️ Telemetry Runner: Diagnostics & Hardware Game")
    root.geometry("650x900")
    root.configure(bg="#121212")

    main_frame = tk.Frame(root, bg="#121212")
    main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    DiagnosticDashboard(main_frame, telemetry)

    tk.Frame(main_frame, height=2, bg="#333333").pack(fill=tk.X, pady=15)

    engine = HardwareGameEngine(telemetry)
    game_frame = tk.Frame(main_frame, bg="#121212")
    game_frame.pack(fill=tk.BOTH, expand=True)
    renderer = GameRenderer(game_frame)

    def game_loop() -> None:
        if not engine.is_game_over:
            engine.update()
        renderer.render(engine)

        sleep_time = engine.next_frame - time.monotonic()
        if sleep_time > 0:
            root.after(max(1, int(sleep_time * 1000)), game_loop)
        else:
            engine.next_frame = time.monotonic()
            root.after(1, game_loop)

    def handle_jump(event=None) -> None:
        del event
        engine.handle_jump()

    def handle_quit(event=None) -> None:
        del event
        root.destroy()

    def handle_restart(event=None) -> None:
        del event
        if engine.is_game_over:
            engine.reset_game()

    root.bind("<space>", handle_jump)
    root.bind("q", handle_quit)
    root.bind("<Return>", handle_restart)

    game_loop()
    root.mainloop()


if __name__ == "__main__":
    main()
