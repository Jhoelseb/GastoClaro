from decimal import Decimal

from gastoclaro.domain.entities.budget import Budget
from gastoclaro.domain.entities.category import ExpenseCategory
from gastoclaro.infrastructure.database.sqlite_database import SQLiteDatabase


class SQLiteBudgetRepository:
    def __init__(self, database: SQLiteDatabase) -> None:
        self._database = database

    def save(self, budget: Budget) -> Budget:
        with self._database.connection() as connection:
            connection.execute(
                """
                INSERT INTO budgets (category, monthly_amount)
                VALUES (?, ?)
                ON CONFLICT(category)
                DO UPDATE SET monthly_amount = excluded.monthly_amount
                """,
                (
                    budget.category.value,
                    str(budget.monthly_amount),
                ),
            )

        return budget

    def get_by_category(
        self,
        category: ExpenseCategory,
    ) -> Budget | None:
        with self._database.connection() as connection:
            row = connection.execute(
                """
                SELECT category, monthly_amount
                FROM budgets
                WHERE category = ?
                """,
                (category.value,),
            ).fetchone()

        if row is None:
            return None

        return Budget(
            category=ExpenseCategory(row["category"]),
            monthly_amount=Decimal(row["monthly_amount"]),
        )
