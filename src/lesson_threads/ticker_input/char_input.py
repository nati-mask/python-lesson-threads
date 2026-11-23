import sys
import termios
import tty
from queue import Queue

from .cli_screen import CliScreen


def start_input(queue: Queue[str], screen: CliScreen) -> None:
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)

    try:
        tty.setcbreak(fd)
        while True:
            char = sys.stdin.read(1)
            if char in ("\r", "\n"):
                break
            queue.put(char)
            screen.add_char(char)
            screen.draw()

    finally:
        screen.print_line("\nStopped")
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
