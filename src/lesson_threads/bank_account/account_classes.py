from typing import TypedDict


class AccountJobResult(TypedDict):
    id: str
    details: str
    took: float


class AccountError(Exception):
    pass
