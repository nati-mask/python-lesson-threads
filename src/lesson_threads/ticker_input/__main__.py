from queue import Queue
from threading import Event as ThreadEvent
from threading import Thread

from .char_input import start_input
from .cli_screen import CliScreen
from .ticker import start_ticking

stop = ThreadEvent()
queue: Queue[str] = Queue()
screen = CliScreen()

ticker_thread = Thread(
    target=start_ticking,
    args=(
        1,
        stop,
        screen,
    ),
)
ticker_thread.start()

try:
    screen.draw_base()
    start_input(queue, screen)

except KeyboardInterrupt:
    pass

finally:
    stop.set()
    ticker_thread.join(10)
    if ticker_thread.is_alive():
        print("Warning: Ticker didn't stop in time!")
    print("You typed:")
    while not queue.empty():
        print(queue.get(), end="", flush=True)

    print()
