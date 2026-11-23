import sys
import termios
import tty
from queue import Queue


def start_input(queue: Queue[str]) -> None:
    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)

    try:
        tty.setcbreak(fd)
        while True:
            char = sys.stdin.read(1)
            if char in ("\r", "\n"):
                break
            queue.put(char)
    finally:
        print("Stopped")
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
