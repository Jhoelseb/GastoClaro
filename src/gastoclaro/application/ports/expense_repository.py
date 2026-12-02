from datetime import date
from typing import Protocol

from gastoclaro.domain.entities.expense import Expense


class ExpenseRepository(Protocol):
    def save(self, expense: Expense) -> Expense: ...

    def list_between(
        self,
        start_date: date,
        end_date: date,
    ) -> list[Expense]: ...
