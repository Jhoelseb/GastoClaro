from calendar import monthrange
from decimal import Decimal

from gastoclaro.application.dtos.expense_dto import (
    CreateExpenseRequest,
    ExpenseResponse,
)
from gastoclaro.application.ports.budget_repository import BudgetRepository
from gastoclaro.application.ports.expense_repository import ExpenseRepository
from gastoclaro.domain.business_rules import ALERT_THRESHOLD_PERCENT
from gastoclaro.domain.entities.expense import Expense


class CreateExpenseUseCase:
    def __init__(
        self,
        expense_repository: ExpenseRepository,
        budget_repository: BudgetRepository,
    ) -> None:
        self._expense_repository = expense_repository
        self._budget_repository = budget_repository

    def execute(self, request: CreateExpenseRequest) -> ExpenseResponse:
        expense = Expense(
            amount=request.amount,
            category=request.category,
            expense_date=request.expense_date,
            description=request.description,
        )

        budget = self._budget_repository.get_by_category(expense.category)

        alert = None

        if budget is not None:
            year = expense.expense_date.year
            month = expense.expense_date.month

            first_day = expense.expense_date.replace(day=1)
            last_day = expense.expense_date.replace(day=monthrange(year, month)[1])

            existing_expenses = self._expense_repository.list_between(
                first_day,
                last_day,
            )

            total_spent = (
                sum(
                    (
                        item.amount
                        for item in existing_expenses
                        if item.category == expense.category
                    ),
                    Decimal("0"),
                )
                + expense.amount
            )

            if total_spent > budget.monthly_amount:
                alert = "EXCEDIDO"
            elif (
                total_spent / budget.monthly_amount * Decimal("100")
                >= ALERT_THRESHOLD_PERCENT
            ):
                alert = "CERCA DEL LÍMITE"

        saved_expense = self._expense_repository.save(expense)

        return ExpenseResponse(
            amount=saved_expense.amount,
            category=saved_expense.category.value,
            expense_date=saved_expense.expense_date,
            description=saved_expense.description,
            alert=alert,
        )
