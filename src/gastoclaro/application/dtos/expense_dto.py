from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class CreateExpenseRequest:
    amount: Decimal
    category: str
    expense_date: date
    description: str


@dataclass(frozen=True, slots=True)
class ListExpensesRequest:
    start_date: date
    end_date: date
    category: str | None = None


@dataclass(frozen=True, slots=True)
class ExpenseResponse:
    amount: Decimal
    category: str
    expense_date: date
    description: str
    alert: str | None = None
