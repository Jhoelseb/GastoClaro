from datetime import date, datetime, timedelta
from decimal import Decimal

import pytest

from gastoclaro.domain.entities.budget import Budget
from gastoclaro.domain.entities.category import ExpenseCategory
from gastoclaro.domain.entities.expense import Expense

# ==========================================
# PRUEBAS DE LA ENTIDAD EXPENSE
# ==========================================


def test_expense_accepts_valid_data():
    expense = Expense(
        amount=Decimal("25.50"),
        category=ExpenseCategory.FOOD,
        expense_date=date.today(),
        description=" Almuerzo ",
    )

    assert expense.amount == Decimal("25.50")
    assert expense.category == ExpenseCategory.FOOD
    assert expense.description == "Almuerzo"


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-10")])
def test_expense_rejects_non_positive_amount(amount):
    with pytest.raises(ValueError, match="mayor que cero"):
        Expense(amount, ExpenseCategory.FOOD, date.today(), "Prueba")


@pytest.mark.parametrize("amount", [Decimal("300.01"), Decimal("450")])
def test_expense_rejects_amount_above_maximum(amount):
    with pytest.raises(ValueError, match="máximo permitido"):
        Expense(amount, ExpenseCategory.FOOD, date.today(), "Prueba")


def test_expense_accepts_exact_maximum():
    expense = Expense(Decimal("300"), ExpenseCategory.FOOD, date.today(), "Compra")

    assert expense.amount == Decimal("300")


def test_expense_rejects_invalid_category():
    with pytest.raises(ValueError, match="categoría seleccionada"):
        Expense(Decimal("50"), "Turismo", date.today(), "Viaje")


def test_expense_rejects_future_date():
    future_date = date.today() + timedelta(days=1)

    with pytest.raises(ValueError, match="fechas futuras"):
        Expense(Decimal("50"), ExpenseCategory.FOOD, future_date, "Compra")


def test_expense_rejects_datetime_instead_of_date():
    with pytest.raises(ValueError, match="fecha del gasto"):
        Expense(Decimal("50"), ExpenseCategory.FOOD, datetime.now(), "Compra")


def test_expense_rejects_empty_description():
    with pytest.raises(ValueError, match="descripción"):
        Expense(Decimal("50"), ExpenseCategory.FOOD, date.today(), "   ")


def test_expense_rejects_non_finite_amount():
    with pytest.raises(ValueError, match="número finito"):
        Expense(Decimal("NaN"), ExpenseCategory.FOOD, date.today(), "Compra")


# ==========================================
# PRUEBAS DE LA ENTIDAD BUDGET
# ==========================================


def test_budget_accepts_valid_data():
    budget = Budget(ExpenseCategory.FOOD, Decimal("1000"))

    assert budget.category == ExpenseCategory.FOOD
    assert budget.monthly_amount == Decimal("1000")


@pytest.mark.parametrize("amount", [Decimal("0"), Decimal("-100")])
def test_budget_rejects_non_positive_amount(amount):
    with pytest.raises(ValueError, match="mayor que cero"):
        Budget(ExpenseCategory.FOOD, amount)


def test_budget_rejects_invalid_category():
    with pytest.raises(ValueError, match="categoría del presupuesto"):
        Budget("Turismo", Decimal("500"))
