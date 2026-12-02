from datetime import date, timedelta
from decimal import Decimal

import pytest

from gastoclaro.application.dtos.budget_dto import SaveBudgetRequest
from gastoclaro.application.dtos.expense_dto import CreateExpenseRequest
from gastoclaro.application.dtos.summary_dto import MonthlySummaryRequest
from gastoclaro.application.use_cases.create_expense import CreateExpenseUseCase
from gastoclaro.application.use_cases.get_monthly_summary import (
    GetMonthlySummaryUseCase,
)
from gastoclaro.application.use_cases.set_budget import SetBudgetUseCase
from gastoclaro.domain.entities.budget import Budget
from gastoclaro.domain.entities.category import ExpenseCategory
from gastoclaro.domain.entities.expense import Expense
from gastoclaro.infrastructure.database.sqlite_budget_repository import (
    SQLiteBudgetRepository,
)
from gastoclaro.infrastructure.database.sqlite_database import SQLiteDatabase
from gastoclaro.infrastructure.database.sqlite_expense_repository import (
    SQLiteExpenseRepository,
)


@pytest.fixture
def database(tmp_path):
    db = SQLiteDatabase(tmp_path / "gastoclaro_test.db")
    db.initialize()
    return db


def make_expense(
    amount,
    category=ExpenseCategory.FOOD,
    expense_date=None,
):
    return Expense(
        amount=Decimal(str(amount)),
        category=category,
        expense_date=expense_date or date.today(),
        description="Compra de integración",
    )


def test_sqlite_saves_and_recovers_expense(database):
    repository = SQLiteExpenseRepository(database)
    expense = make_expense("75.50")

    repository.save(expense)

    # Se crea otro repositorio para comprobar la persistencia.
    reopened_repository = SQLiteExpenseRepository(database)

    result = reopened_repository.list_between(
        date.today(),
        date.today(),
    )

    assert len(result) == 1
    assert result[0].amount == Decimal("75.50")
    assert result[0].category == ExpenseCategory.FOOD
    assert result[0].description == "Compra de integración"


def test_sqlite_filters_expenses_by_date(database):
    repository = SQLiteExpenseRepository(database)

    today = date.today()
    yesterday = today - timedelta(days=1)
    older_date = today - timedelta(days=3)

    repository.save(make_expense("50", expense_date=older_date))
    repository.save(make_expense("30", expense_date=yesterday))
    repository.save(make_expense("20", expense_date=today))

    result = repository.list_between(yesterday, today)

    assert len(result) == 2
    assert all(yesterday <= expense.expense_date <= today for expense in result)


def test_sqlite_returns_empty_list_when_no_expenses(database):
    repository = SQLiteExpenseRepository(database)

    result = repository.list_between(
        date.today(),
        date.today(),
    )

    assert result == []


def test_sqlite_saves_and_recovers_budget(database):
    repository = SQLiteBudgetRepository(database)

    budget = Budget(
        category=ExpenseCategory.FOOD,
        monthly_amount=Decimal("1500"),
    )

    repository.save(budget)

    reopened_repository = SQLiteBudgetRepository(database)
    result = reopened_repository.get_by_category(ExpenseCategory.FOOD)

    assert result is not None
    assert result.monthly_amount == Decimal("1500")


def test_sqlite_updates_existing_budget(database):
    repository = SQLiteBudgetRepository(database)

    first_budget = Budget(
        category=ExpenseCategory.FOOD,
        monthly_amount=Decimal("1000"),
    )

    updated_budget = Budget(
        category=ExpenseCategory.FOOD,
        monthly_amount=Decimal("1800"),
    )

    repository.save(first_budget)
    repository.save(updated_budget)

    result = repository.get_by_category(ExpenseCategory.FOOD)

    assert result is not None
    assert result.monthly_amount == Decimal("1800")


def test_sqlite_keeps_budget_categories_independent(database):
    repository = SQLiteBudgetRepository(database)

    food_budget = Budget(
        category=ExpenseCategory.FOOD,
        monthly_amount=Decimal("1000"),
    )

    health_budget = Budget(
        category=ExpenseCategory.HEALTH,
        monthly_amount=Decimal("500"),
    )

    repository.save(food_budget)
    repository.save(health_budget)

    assert repository.get_by_category(ExpenseCategory.FOOD).monthly_amount == Decimal(
        "1000"
    )

    assert repository.get_by_category(ExpenseCategory.HEALTH).monthly_amount == Decimal(
        "500"
    )

    assert repository.get_by_category(ExpenseCategory.TRANSPORT) is None


def test_sqlite_works_with_application_use_cases(database):
    expense_repository = SQLiteExpenseRepository(database)
    budget_repository = SQLiteBudgetRepository(database)

    set_budget = SetBudgetUseCase(budget_repository)

    set_budget.execute(
        SaveBudgetRequest(
            category=ExpenseCategory.FOOD.value,
            monthly_amount=Decimal("1000"),
        )
    )

    create_expense = CreateExpenseUseCase(
        expense_repository,
        budget_repository,
    )

    for index in range(3):
        result = create_expense.execute(
            CreateExpenseRequest(
                amount=Decimal("260"),
                category=ExpenseCategory.FOOD.value,
                expense_date=date.today(),
                description=f"Compra mensual {index + 1}",
            )
        )

    assert result.alert == "CERCA DEL LÍMITE"

    summary_use_case = GetMonthlySummaryUseCase(
        expense_repository,
        budget_repository,
    )

    summary = summary_use_case.execute(
        MonthlySummaryRequest(
            year=date.today().year,
            month=date.today().month,
        )
    )

    food = next(
        item
        for item in summary.categories
        if item.category == ExpenseCategory.FOOD.value
    )

    assert food.total_spent == Decimal("780")
    assert food.usage_percentage == Decimal("78.00")
    assert food.status == "CERCA DEL LÍMITE"
