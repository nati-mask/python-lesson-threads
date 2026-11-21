from lesson_threads.bank_account import BankAccount
from lesson_threads.math_helpers import double


def main() -> None:
    print(f"Hello from lesson-threads! Double: {double(21)}")
    account = BankAccount(30)
    account.withdraw(5)
    print(f"The balance: {account.balance}")
    account.withdraw(30)
