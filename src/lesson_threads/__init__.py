import asyncio
import time
from concurrent.futures import ThreadPoolExecutor

from lesson_threads.bank_account import AccountError, AccountJobResult, BankAccount


async def heartbeat(duration: float = 10, tick_time: float = 0.2) -> None:
    times = round(duration / tick_time)
    for i in range(times):
        print(".", end="", flush=True)
        await asyncio.sleep(tick_time)
    print(".")


async def fetch_doc(account: BankAccount) -> str:
    # return account.generate_doc()  # Uncomment to block the event loop
    return await asyncio.to_thread(account.generate_doc)


async def async_main(account: BankAccount) -> None:
    print("Starting async loop...\nLoading details...")

    loading_start = time.perf_counter()
    tasks: list[asyncio.Task[AccountJobResult]] = []

    try:
        async with asyncio.TaskGroup() as tg:
            tasks = [
                tg.create_task(account.load_details("#1", 1.5, True)),
                tg.create_task(account.load_details("#2", 1)),
                tg.create_task(account.load_details("#3", 2)),
            ]

    except* AccountError:
        print("Loading stopped with failures:")

    for task in tasks:
        if task.cancelled():
            continue
        if (err := task.exception()) is not None:
            print(f"Failed ====> : {err}")
        else:
            print(f"Succeeded => : {task.result()}")

    print(f"Loading phase took: {time.perf_counter() - loading_start:.3f}s")

    print("Starting heartbeat and fetching doc...")
    heartbeat_start = time.perf_counter()
    async with asyncio.TaskGroup() as tg:
        tg.create_task(heartbeat(5))
        doc_task = tg.create_task(fetch_doc(account))

    print(f"The generated doc: {doc_task.result()}")
    print(f"Heartbeat phase took: {time.perf_counter() - heartbeat_start:.3f}s")


def withdraw_concurrently(account: BankAccount, withdraws: list[int]) -> None:
    with ThreadPoolExecutor(max_workers=16) as pool:
        futures = [pool.submit(account.withdraw, amount) for amount in withdraws]

    for i, future in enumerate(futures):
        try:
            future.result()
        except ValueError as e:
            print(f"Withdraw #{i + 1} of {withdraws[i]} failed: {e}")


def main() -> None:
    account = BankAccount(30)
    withdraw_concurrently(account, [5, 20, 25])

    print(f"The balance: {account.balance}")

    asyncio.run(async_main(account))
