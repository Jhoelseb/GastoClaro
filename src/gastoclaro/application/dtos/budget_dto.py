from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class SaveBudgetRequest:
    category: str
    monthly_amount: Decimal


@dataclass(frozen=True, slots=True)
class GetBudgetRequest:
    category: str


@dataclass(frozen=True, slots=True)
class BudgetResponse:
    category: str
    monthly_amount: Decimal
