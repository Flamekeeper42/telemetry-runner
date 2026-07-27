"""Telemetry Runner application entry point."""

import argparse
import json

from telemetry.select import TELEMETRY_MODES, create_telemetry_provider


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--telemetry",
        choices=TELEMETRY_MODES,
        default="auto",
        help="telemetry provider mode (default: auto)",
    )
    parser.add_argument(
        "--probe",
        action="store_true",
        help="print selected mode and capabilities without opening the GUI",
    )
    return parser


def main(argv=None) -> None:
    args = build_parser().parse_args(argv)
    telemetry = create_telemetry_provider(args.telemetry)

    if args.probe:
        print(
            json.dumps(
                {
                    "requested_mode": args.telemetry,
                    "selected_mode": telemetry.mode_name,
                    "capabilities": telemetry.get_capabilities(),
                },
                indent=2,
                sort_keys=True,
            )
        )
        return

    run_gui(telemetry)


def run_gui(telemetry) -> None:
    """Import and start the graphical components only when requested."""
    import time
    import tkinter as tk

    from dashboard import DiagnosticDashboard
    from game.engine import HardwareGameEngine
    from game.rendering import GameRenderer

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
