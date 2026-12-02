from gastoclaro.application.dtos.expense_dto import (
    CreateExpenseRequest,
    ExpenseResponse,
    ListExpensesRequest,
)
from gastoclaro.application.use_cases.create_expense import CreateExpenseUseCase
from gastoclaro.application.use_cases.list_expenses import ListExpensesUseCase


class ExpenseController:
    def __init__(
        self,
        create_expense_use_case: CreateExpenseUseCase,
        list_expenses_use_case: ListExpensesUseCase,
    ) -> None:
        self._create_expense = create_expense_use_case
        self._list_expenses = list_expenses_use_case

    def create_expense(
        self,
        request: CreateExpenseRequest,
    ) -> ExpenseResponse:
        return self._create_expense.execute(request)

    def list_expenses(
        self,
        request: ListExpensesRequest,
    ) -> list[ExpenseResponse]:
        return self._list_expenses.execute(request)
