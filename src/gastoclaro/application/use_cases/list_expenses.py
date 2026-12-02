from gastoclaro.application.dtos.expense_dto import (
    ExpenseResponse,
    ListExpensesRequest,
)
from gastoclaro.application.ports.expense_repository import ExpenseRepository
from gastoclaro.domain.entities.category import ExpenseCategory


class ListExpensesUseCase:
    def __init__(self, expense_repository: ExpenseRepository) -> None:
        self._expense_repository = expense_repository

    def execute(
        self,
        request: ListExpensesRequest,
    ) -> list[ExpenseResponse]:
        if request.start_date > request.end_date:
            raise ValueError("La fecha inicial no puede superar la fecha final.")

        category = None

        if request.category is not None:
            try:
                category = ExpenseCategory(request.category)
            except (ValueError, TypeError) as exc:
                raise ValueError("La categoría seleccionada no existe.") from exc

        expenses = self._expense_repository.list_between(
            request.start_date,
            request.end_date,
        )

        if category is not None:
            expenses = [expense for expense in expenses if expense.category == category]

        return [
            ExpenseResponse(
                amount=expense.amount,
                category=expense.category.value,
                expense_date=expense.expense_date,
                description=expense.description,
            )
            for expense in expenses
        ]
