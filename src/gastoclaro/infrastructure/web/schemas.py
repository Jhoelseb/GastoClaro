from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ExpenseCreateSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    amount: Decimal = Field(gt=0)
    category: str
    expense_date: date
    description: str = Field(min_length=1)


class ExpenseResponseSchema(BaseModel):
    amount: Decimal
    category: str
    expense_date: date
    description: str
    alert: str | None = None


class BudgetCreateSchema(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: str
    monthly_amount: Decimal = Field(gt=0)


class BudgetResponseSchema(BaseModel):
    category: str
    monthly_amount: Decimal


class CategorySummarySchema(BaseModel):
    category: str
    total_spent: Decimal
    budget_amount: Decimal | None
    remaining: Decimal | None
    usage_percentage: Decimal | None
    status: str


class MonthlySummarySchema(BaseModel):
    year: int
    month: int
    categories: list[CategorySummarySchema]
