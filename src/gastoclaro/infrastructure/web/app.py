from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from gastoclaro.adapters.controllers.budget_controller import BudgetController
from gastoclaro.adapters.controllers.expense_controller import ExpenseController
from gastoclaro.adapters.controllers.summary_controller import SummaryController
from gastoclaro.application.use_cases.create_expense import CreateExpenseUseCase
from gastoclaro.application.use_cases.get_budget import GetBudgetUseCase
from gastoclaro.application.use_cases.get_monthly_summary import (
    GetMonthlySummaryUseCase,
)
from gastoclaro.application.use_cases.list_expenses import ListExpensesUseCase
from gastoclaro.application.use_cases.set_budget import SetBudgetUseCase
from gastoclaro.infrastructure.database.sqlite_budget_repository import (
    SQLiteBudgetRepository,
)
from gastoclaro.infrastructure.database.sqlite_database import SQLiteDatabase
from gastoclaro.infrastructure.database.sqlite_expense_repository import (
    SQLiteExpenseRepository,
)
from gastoclaro.infrastructure.web.routes import (
    budgets,
    expenses,
    health,
    summary,
)


def create_app(
    database_path: str | Path = "data/gastoclaro.db",
) -> FastAPI:

    application = FastAPI(
        title="GastoClaro",
        description=(
            "Sistema de gestión de gastos personales "
            "desarrollado con Clean Architecture."
        ),
        version="1.0.0",
    )

    # Archivos estáticos del dashboard
    static_directory = Path(__file__).parent / "static"

    application.mount(
        "/static",
        StaticFiles(directory=static_directory),
        name="static",
    )

    # Base de datos
    database = SQLiteDatabase(database_path)
    database.initialize()

    expense_repository = SQLiteExpenseRepository(database)
    budget_repository = SQLiteBudgetRepository(database)

    # Casos de uso
    create_expense_use_case = CreateExpenseUseCase(
        expense_repository,
        budget_repository,
    )

    list_expenses_use_case = ListExpensesUseCase(
        expense_repository,
    )

    set_budget_use_case = SetBudgetUseCase(
        budget_repository,
    )

    get_budget_use_case = GetBudgetUseCase(
        budget_repository,
    )

    monthly_summary_use_case = GetMonthlySummaryUseCase(
        expense_repository,
        budget_repository,
    )

    # Controladores
    application.state.database = database

    application.state.expense_controller = ExpenseController(
        create_expense_use_case,
        list_expenses_use_case,
    )

    application.state.budget_controller = BudgetController(
        set_budget_use_case,
        get_budget_use_case,
    )

    application.state.summary_controller = SummaryController(
        monthly_summary_use_case,
    )

    # Rutas de la API
    application.include_router(expenses.router)
    application.include_router(budgets.router)
    application.include_router(summary.router)
    application.include_router(health.router)

    # Dashboard principal
    @application.get("/", tags=["Interfaz"], include_in_schema=False)
    def dashboard():
        return FileResponse(static_directory / "index.html")

    # Información de la API
    @application.get("/api", tags=["Sistema"])
    def api_root():
        return {
            "application": "GastoClaro",
            "message": "API funcionando correctamente.",
            "documentation": "/docs",
        }

    return application
