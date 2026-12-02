from datetime import date, timedelta
from decimal import Decimal

from gastoclaro.adapters.repositories.in_memory_budget_repository import (
    InMemoryBudgetRepository,
)
from gastoclaro.adapters.repositories.in_memory_expense_repository import (
    InMemoryExpenseRepository,
)
from gastoclaro.domain.entities.budget import Budget
from gastoclaro.domain.entities.category import ExpenseCategory
from gastoclaro.domain.entities.expense import Expense


def make_expense(amount, expense_date=None):
    return Expense(
        amount=Decimal(str(amount)),
        category=ExpenseCategory.FOOD,
        expense_date=expense_date or date.today(),
        description="Compra de prueba",
    )


def test_in_memory_expense_repository_saves_expense():
    repository = InMemoryExpenseRepository()
    expense = make_expense("50")

    saved = repository.save(expense)

    assert saved == expense


def test_in_memory_expense_repository_lists_date_range():
    repository = InMemoryExpenseRepository()

    today = date.today()
    older_date = today - timedelta(days=3)
    start_date = today - timedelta(days=2)
    end_date = today - timedelta(days=1)

    repository.save(make_expense("50", older_date))
    repository.save(make_expense("30", start_date))
    repository.save(make_expense("20", end_date))

    result = repository.list_between(start_date, end_date)

    assert len(result) == 2
    assert all(start_date <= item.expense_date <= end_date for item in result)


def test_in_memory_expense_repository_returns_empty_list():
    repository = InMemoryExpenseRepository()

    result = repository.list_between(date.today(), date.today())

    assert result == []


def test_in_memory_budget_repository_saves_budget():
    repository = InMemoryBudgetRepository()
    budget = Budget(
        category=ExpenseCategory.FOOD,
        monthly_amount=Decimal("1000"),
    )

    saved = repository.save(budget)

    assert saved == budget


def test_in_memory_budget_repository_updates_existing_budget():
    repository = InMemoryBudgetRepository()

    first = Budget(ExpenseCategory.FOOD, Decimal("1000"))
    updated = Budget(ExpenseCategory.FOOD, Decimal("1500"))

    repository.save(first)
    repository.save(updated)

    result = repository.get_by_category(ExpenseCategory.FOOD)

    assert result == updated
    assert result.monthly_amount == Decimal("1500")


def test_in_memory_budget_repository_returns_none_when_missing():
    repository = InMemoryBudgetRepository()

    result = repository.get_by_category(ExpenseCategory.HEALTH)

    assert result is None
