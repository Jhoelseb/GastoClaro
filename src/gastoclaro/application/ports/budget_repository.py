from typing import Protocol

from gastoclaro.domain.entities.budget import Budget
from gastoclaro.domain.entities.category import ExpenseCategory


class BudgetRepository(Protocol):
    def save(self, budget: Budget) -> Budget: ...

    def get_by_category(
        self,
        category: ExpenseCategory,
    ) -> Budget | None: ...
