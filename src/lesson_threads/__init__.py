import asyncio
import time
from concurrent.futures import ThreadPoolExecutor

from lesson_threads.bank_account import AccountError, AccountJobResult, BankAccount


async def async_main(account: BankAccount) -> None:
    print("Starting async loop...\nLoading details...")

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

    start = time.perf_counter()
    asyncio.run(async_main(account))
    print(f"Processed in: {time.perf_counter() - start:.3f}s")
