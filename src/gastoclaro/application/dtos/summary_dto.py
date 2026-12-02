from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class MonthlySummaryRequest:
    year: int
    month: int


@dataclass(frozen=True, slots=True)
class CategorySummaryResponse:
    category: str
    total_spent: Decimal
    budget_amount: Decimal | None
    remaining: Decimal | None
    usage_percentage: Decimal | None
    status: str


@dataclass(frozen=True, slots=True)
class MonthlySummaryResponse:
    year: int
    month: int
    categories: list[CategorySummaryResponse]
