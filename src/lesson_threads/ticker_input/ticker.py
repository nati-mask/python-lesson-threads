from threading import Event as ThreadEvent


def start_ticking(interval: int, stop: ThreadEvent) -> None:
    elapsed = 0
    while not stop.wait(interval):
        elapsed += interval
        print(f"Time elapsed: {elapsed}")

    print(f"Ticker done, total {elapsed}s")
