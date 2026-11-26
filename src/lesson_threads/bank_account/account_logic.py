import asyncio
import time
from dataclasses import dataclass, field
from threading import Lock

from .account_classes import AccountError, AccountJobResult


@dataclass
class BankAccount:
    balance: int
    _lock: Lock = field(default_factory=Lock, init=False, repr=False, compare=False)

    def deposit(self, amount: int) -> int:
        with self._lock:
            self.balance += amount
            return self.balance

    def withdraw(self, amount: int) -> int:
        with self._lock:
            if self.balance < amount:
                raise ValueError("insufficient funds")
            time.sleep(0.2)
            self.balance -= amount
            return self.balance

    async def load_details(
        self, label: str, test_time: float, throw: bool = False
    ) -> AccountJobResult:
        try:
            await asyncio.sleep(test_time)
        except asyncio.CancelledError:
            print(f"Load {label} is being cancelled now")
            raise

        if throw:
            raise AccountError(f"Loading failed for {label}.")

        return {"id": label, "details": "success", "took": test_time}

    def generate_doc(self) -> str:
        with self._lock:
            time.sleep(3)
            return "I am a boring document."
