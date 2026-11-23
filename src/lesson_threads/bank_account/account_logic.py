import asyncio
from dataclasses import dataclass


@dataclass()
class BankAccount:
    balance: int

    def deposit(self, amount: int) -> int:
        self.balance += amount
        return self.balance

    def withdraw(self, amount: int) -> int:
        if self.balance < amount:
            raise ValueError("insufficient funds")
        self.balance -= amount
        return self.balance

    async def load_details(self) -> str:
        await asyncio.sleep(3)
        return '{ "details": "success" }'
