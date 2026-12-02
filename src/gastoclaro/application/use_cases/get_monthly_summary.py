from calendar import monthrange
from datetime import date
from decimal import Decimal

from gastoclaro.application.dtos.summary_dto import (
    CategorySummaryResponse,
    MonthlySummaryRequest,
    MonthlySummaryResponse,
)
from gastoclaro.application.ports.budget_repository import BudgetRepository
from gastoclaro.application.ports.expense_repository import ExpenseRepository
from gastoclaro.domain.business_rules import ALERT_THRESHOLD_PERCENT
from gastoclaro.domain.entities.category import ExpenseCategory


class GetMonthlySummaryUseCase:
    def __init__(
        self,
        expense_repository: ExpenseRepository,
        budget_repository: BudgetRepository,
    ) -> None:
        self._expense_repository = expense_repository
        self._budget_repository = budget_repository

    def execute(
        self,
        request: MonthlySummaryRequest,
    ) -> MonthlySummaryResponse:
        first_day = date(request.year, request.month, 1)
        last_day = date(
            request.year,
            request.month,
            monthrange(request.year, request.month)[1],
        )

        expenses = self._expense_repository.list_between(
            first_day,
            last_day,
        )

        categories = []

        for category in ExpenseCategory:
            total = sum(
                (
                    expense.amount
                    for expense in expenses
                    if expense.category == category
                ),
                Decimal("0"),
            )

            budget = self._budget_repository.get_by_category(category)

            if budget is None:
                result = CategorySummaryResponse(
                    category=category.value,
                    total_spent=total,
                    budget_amount=None,
                    remaining=None,
                    usage_percentage=None,
                    status="SIN PRESUPUESTO",
                )
            else:
                budget_amount = budget.monthly_amount
                remaining = budget_amount - total
                percentage = (total / budget_amount * Decimal("100")).quantize(
                    Decimal("0.01")
                )

                if total > budget_amount:
                    status = "EXCEDIDO"
                elif percentage >= ALERT_THRESHOLD_PERCENT:
                    status = "CERCA DEL LÍMITE"
                else:
                    status = "OK"

                result = CategorySummaryResponse(
                    category=category.value,
                    total_spent=total,
                    budget_amount=budget_amount,
                    remaining=remaining,
                    usage_percentage=percentage,
                    status=status,
                )

            categories.append(result)

        return MonthlySummaryResponse(
            year=request.year,
            month=request.month,
            categories=categories,
        )
