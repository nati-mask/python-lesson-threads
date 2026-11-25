import asyncio
from concurrent.futures import ThreadPoolExecutor

from lesson_threads.bank_account import BankAccount


async def async_main(account: BankAccount) -> None:
    print("Hello from lesson-threads! starting async loop...")
    print(await account.load_details())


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

    print("Loading details...")
    asyncio.run(async_main(account))
