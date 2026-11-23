from threading import Event as ThreadEvent

from .cli_screen import CliScreen


def start_ticking(interval: int, stop: ThreadEvent, screen: CliScreen) -> None:
    elapsed = 0
    while not stop.wait(interval):
        elapsed += interval
        screen.set_elapsed(elapsed)
        screen.draw()

    screen.print_line(f"Ticker done, total {elapsed}s")
