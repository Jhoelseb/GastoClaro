from gastoclaro.domain.entities.budget import Budget
from gastoclaro.domain.entities.category import ExpenseCategory


class InMemoryBudgetRepository:
    def __init__(self) -> None:
        self._budgets: dict[ExpenseCategory, Budget] = {}

    def save(self, budget: Budget) -> Budget:
        self._budgets[budget.category] = budget
        return budget

    def get_by_category(
        self,
        category: ExpenseCategory,
    ) -> Budget | None:
        return self._budgets.get(category)
