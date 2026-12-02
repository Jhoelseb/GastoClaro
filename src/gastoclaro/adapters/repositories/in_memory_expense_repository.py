from datetime import date

from gastoclaro.domain.entities.expense import Expense


class InMemoryExpenseRepository:
    def __init__(self) -> None:
        self._expenses: list[Expense] = []

    def save(self, expense: Expense) -> Expense:
        self._expenses.append(expense)
        return expense

    def list_between(
        self,
        start_date: date,
        end_date: date,
    ) -> list[Expense]:
        return [
            expense
            for expense in self._expenses
            if start_date <= expense.expense_date <= end_date
        ]
