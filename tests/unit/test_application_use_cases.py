from datetime import date, timedelta
from decimal import Decimal

import pytest

from gastoclaro.application.dtos.budget_dto import (
    GetBudgetRequest,
    SaveBudgetRequest,
)
from gastoclaro.application.dtos.expense_dto import (
    CreateExpenseRequest,
    ListExpensesRequest,
)
from gastoclaro.application.dtos.summary_dto import MonthlySummaryRequest
from gastoclaro.application.use_cases.create_expense import CreateExpenseUseCase
from gastoclaro.application.use_cases.get_budget import GetBudgetUseCase
from gastoclaro.application.use_cases.get_monthly_summary import (
    GetMonthlySummaryUseCase,
)
from gastoclaro.application.use_cases.list_expenses import ListExpensesUseCase
from gastoclaro.application.use_cases.set_budget import SetBudgetUseCase
from gastoclaro.domain.entities.budget import Budget
from gastoclaro.domain.entities.category import ExpenseCategory
from gastoclaro.domain.entities.expense import Expense


class FakeExpenseRepository:
    def __init__(self, expenses=None):
        self.expenses = list(expenses or [])

    def save(self, expense):
        self.expenses.append(expense)
        return expense

    def list_between(self, start_date, end_date):
        return [
            expense
            for expense in self.expenses
            if start_date <= expense.expense_date <= end_date
        ]


class FakeBudgetRepository:
    def __init__(self, budgets=None):
        self.budgets = {budget.category: budget for budget in (budgets or [])}

    def save(self, budget):
        self.budgets[budget.category] = budget
        return budget

    def get_by_category(self, category):
        return self.budgets.get(category)


def make_expense(amount, category=ExpenseCategory.FOOD):
    return Expense(
        amount=Decimal(str(amount)),
        category=category,
        expense_date=date.today(),
        description="Gasto de prueba",
    )


def make_budget(amount, category=ExpenseCategory.FOOD):
    return Budget(
        category=category,
        monthly_amount=Decimal(str(amount)),
    )


# ==========================================
# REGISTRO DE GASTOS Y ALERTAS
# ==========================================


def test_register_expense_without_budget():
    expenses = FakeExpenseRepository()
    budgets = FakeBudgetRepository()

    use_case = CreateExpenseUseCase(expenses, budgets)

    result = use_case.execute(
        CreateExpenseRequest(
            Decimal("50"),
            ExpenseCategory.FOOD.value,
            date.today(),
            "Almuerzo",
        )
    )

    assert result.alert is None
    assert len(expenses.expenses) == 1


def test_register_expense_near_budget_limit():
    expenses = FakeExpenseRepository(
        [
            make_expense("300"),
            make_expense("300"),
            make_expense("100"),
        ]
    )
    budgets = FakeBudgetRepository([make_budget("1000")])

    use_case = CreateExpenseUseCase(expenses, budgets)

    result = use_case.execute(
        CreateExpenseRequest(
            Decimal("80"),
            ExpenseCategory.FOOD.value,
            date.today(),
            "Compra",
        )
    )

    assert result.alert == "CERCA DEL LÍMITE"
    assert len(expenses.expenses) == 4


def test_register_expense_at_exact_budget_limit():
    expenses = FakeExpenseRepository(
        [
            make_expense("300"),
            make_expense("300"),
            make_expense("300"),
        ]
    )
    budgets = FakeBudgetRepository([make_budget("1000")])

    use_case = CreateExpenseUseCase(expenses, budgets)

    result = use_case.execute(
        CreateExpenseRequest(
            Decimal("100"),
            ExpenseCategory.FOOD.value,
            date.today(),
            "Compra",
        )
    )

    assert result.alert == "CERCA DEL LÍMITE"
    assert len(expenses.expenses) == 4


def test_register_expense_exceeding_budget_is_saved():
    expenses = FakeExpenseRepository(
        [
            make_expense("300"),
            make_expense("300"),
            make_expense("300"),
        ]
    )
    budgets = FakeBudgetRepository([make_budget("1000")])

    use_case = CreateExpenseUseCase(expenses, budgets)

    result = use_case.execute(
        CreateExpenseRequest(
            Decimal("200"),
            ExpenseCategory.FOOD.value,
            date.today(),
            "Compra excedida",
        )
    )

    assert result.alert == "EXCEDIDO"
    assert len(expenses.expenses) == 4


# ==========================================
# RESUMEN MENSUAL
# ==========================================


def test_monthly_summary_calculates_all_four_statuses():
    expenses = FakeExpenseRepository(
        [
            make_expense("300", ExpenseCategory.FOOD),
            make_expense("300", ExpenseCategory.FOOD),
            make_expense("180", ExpenseCategory.FOOD),
            make_expense("300", ExpenseCategory.TRANSPORT),
            make_expense("250", ExpenseCategory.TRANSPORT),
            make_expense("200", ExpenseCategory.HOUSING),
            make_expense("100", ExpenseCategory.HEALTH),
            make_expense("200", ExpenseCategory.EDUCATION),
        ]
    )

    budgets = FakeBudgetRepository(
        [
            make_budget("1000", ExpenseCategory.FOOD),
            make_budget("500", ExpenseCategory.TRANSPORT),
            make_budget("1000", ExpenseCategory.HOUSING),
            make_budget("200", ExpenseCategory.EDUCATION),
        ]
    )

    use_case = GetMonthlySummaryUseCase(expenses, budgets)

    result = use_case.execute(
        MonthlySummaryRequest(
            year=date.today().year,
            month=date.today().month,
        )
    )

    summaries = {item.category: item for item in result.categories}

    assert len(result.categories) == 5
    assert summaries["Alimentación"].status == "CERCA DEL LÍMITE"
    assert summaries["Transporte"].status == "EXCEDIDO"
    assert summaries["Vivienda"].status == "OK"
    assert summaries["Salud"].status == "SIN PRESUPUESTO"
    assert summaries["Educación"].status == "CERCA DEL LÍMITE"


def test_monthly_summary_calculates_remaining_amount():
    expenses = FakeExpenseRepository(
        [
            make_expense("200"),
        ]
    )
    budgets = FakeBudgetRepository([make_budget("1000")])

    use_case = GetMonthlySummaryUseCase(expenses, budgets)

    result = use_case.execute(
        MonthlySummaryRequest(
            year=date.today().year,
            month=date.today().month,
        )
    )

    food = next(item for item in result.categories if item.category == "Alimentación")

    assert food.total_spent == Decimal("200")
    assert food.remaining == Decimal("800")
    assert food.usage_percentage == Decimal("20.00")


# ==========================================
# CONSULTA DE GASTOS
# ==========================================


def test_list_expenses_filters_by_category():
    expenses = FakeExpenseRepository(
        [
            make_expense("25", ExpenseCategory.FOOD),
            make_expense("40", ExpenseCategory.TRANSPORT),
        ]
    )

    use_case = ListExpensesUseCase(expenses)

    result = use_case.execute(
        ListExpensesRequest(
            start_date=date.today().replace(day=1),
            end_date=date.today(),
            category=ExpenseCategory.FOOD.value,
        )
    )

    assert len(result) == 1
    assert result[0].category == "Alimentación"


def test_list_expenses_rejects_invalid_date_range():
    use_case = ListExpensesUseCase(FakeExpenseRepository())

    with pytest.raises(ValueError, match="fecha inicial"):
        use_case.execute(
            ListExpensesRequest(
                start_date=date.today(),
                end_date=date.today() - timedelta(days=1),
            )
        )


# ==========================================
# GESTIÓN DE PRESUPUESTOS
# ==========================================


def test_set_budget_saves_budget():
    repository = FakeBudgetRepository()
    use_case = SetBudgetUseCase(repository)

    result = use_case.execute(
        SaveBudgetRequest(
            category=ExpenseCategory.FOOD.value,
            monthly_amount=Decimal("1500"),
        )
    )

    assert result.monthly_amount == Decimal("1500")
    assert repository.get_by_category(ExpenseCategory.FOOD) is not None


def test_get_budget_returns_existing_budget():
    repository = FakeBudgetRepository([make_budget("1000")])
    use_case = GetBudgetUseCase(repository)

    result = use_case.execute(GetBudgetRequest(category=ExpenseCategory.FOOD.value))

    assert result is not None
    assert result.monthly_amount == Decimal("1000")


def test_get_budget_returns_none_when_not_defined():
    use_case = GetBudgetUseCase(FakeBudgetRepository())

    result = use_case.execute(GetBudgetRequest(category=ExpenseCategory.FOOD.value))

    assert result is None


def test_get_budget_rejects_invalid_category():
    use_case = GetBudgetUseCase(FakeBudgetRepository())

    with pytest.raises(ValueError, match="categoría"):
        use_case.execute(GetBudgetRequest(category="Turismo"))
