import json
from datetime import date
from decimal import Decimal

import pytest

from gastoclaro.adapters.presenters.output_presenter import (
    OutputPresenter,
)
from gastoclaro.application.dtos.budget_dto import BudgetResponse
from gastoclaro.application.dtos.expense_dto import ExpenseResponse
from gastoclaro.application.dtos.summary_dto import (
    CategorySummaryResponse,
    MonthlySummaryResponse,
)


def test_presenter_generates_expense_text():
    presenter = OutputPresenter()

    expense = ExpenseResponse(
        amount=Decimal("25.00"),
        category="Alimentación",
        expense_date=date(2026, 12, 1),
        description="Compra de prueba",
        alert=None,
    )

    result = presenter.to_text(expense)

    assert "GASTO REGISTRADO" in result
    assert "Compra de prueba" in result
    assert "Bs 25.00" in result


def test_presenter_generates_expense_json():
    presenter = OutputPresenter()

    expense = ExpenseResponse(
        amount=Decimal("25.00"),
        category="Alimentación",
        expense_date=date(2026, 12, 1),
        description="Compra de prueba",
    )

    result = json.loads(presenter.to_json(expense))

    assert result["amount"] == "25.00"
    assert result["category"] == "Alimentación"
    assert result["expense_date"] == "2026-12-01"


def test_presenter_generates_budget_text():
    presenter = OutputPresenter()

    budget = BudgetResponse(
        category="Transporte",
        monthly_amount=Decimal("500.00"),
    )

    result = presenter.to_text(budget)

    assert "PRESUPUESTO GUARDADO" in result
    assert "Transporte" in result
    assert "Bs 500.00" in result


def test_presenter_generates_monthly_summary_json():
    presenter = OutputPresenter()

    summary = MonthlySummaryResponse(
        year=2026,
        month=12,
        categories=[
            CategorySummaryResponse(
                category="Alimentación",
                total_spent=Decimal("250"),
                budget_amount=Decimal("500"),
                remaining=Decimal("250"),
                usage_percentage=Decimal("50"),
                status="OK",
            )
        ],
    )

    result = json.loads(presenter.to_json(summary))

    assert result["year"] == 2026
    assert result["month"] == 12
    assert result["categories"][0]["status"] == "OK"


def test_presenter_generates_monthly_summary_text():
    presenter = OutputPresenter()

    summary = MonthlySummaryResponse(
        year=2026,
        month=12,
        categories=[
            CategorySummaryResponse(
                category="Transporte",
                total_spent=Decimal("100"),
                budget_amount=Decimal("500"),
                remaining=Decimal("400"),
                usage_percentage=Decimal("20"),
                status="OK",
            )
        ],
    )

    result = presenter.to_text(summary)

    assert "RESUMEN MENSUAL" in result
    assert "Transporte" in result
    assert "OK" in result


def test_presenter_rejects_invalid_format():
    presenter = OutputPresenter()

    with pytest.raises(ValueError, match="Formato no válido"):
        presenter.present({}, "xml")
