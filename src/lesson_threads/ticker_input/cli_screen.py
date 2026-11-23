import time
from threading import Lock


class CliScreen:
    def __init__(self) -> None:
        self._elapsed = 0
        self._text = ""
        self._base_drawn = False
        self._lock = Lock()

    def _elapsed_string(self) -> str:
        return f"Time elapsed: {self._elapsed}"

    def _prompt_text(self) -> str:
        return f"> {self._text}"

    def _draw_base(self) -> None:
        print(f"{self._elapsed_string()}\n{self._prompt_text()}", end="", flush=True)
        self._base_drawn = True

    def draw_base(self) -> None:
        with self._lock:
            self._draw_base()

    def set_elapsed(self, elapsed: int) -> None:
        with self._lock:
            self._elapsed = elapsed

    def add_char(self, char: str) -> None:
        with self._lock:
            self._text += char

    def draw(self) -> None:
        with self._lock:
            if not self._base_drawn:
                self._draw_base()

            print("\r\x1b[1A", end="", flush=True)

            time.sleep(0.1)  # simulating slow terminal

            print(
                f"\x1b[2K{self._elapsed_string()}\n"  # erase it, write the tick, newline back down
                f"\x1b[2K{self._prompt_text()}",
                end="",
                flush=True,
            )

    def print_line(self, line: str) -> None:
        with self._lock:
            print(line)
