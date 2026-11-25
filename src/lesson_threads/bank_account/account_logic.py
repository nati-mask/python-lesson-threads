import asyncio
import time
from dataclasses import dataclass, field
from threading import Lock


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

    async def load_details(self) -> str:
        await asyncio.sleep(3)
        return '{ "details": "success" }'
