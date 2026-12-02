from datetime import date
from decimal import Decimal

from gastoclaro.domain.entities.category import ExpenseCategory
from gastoclaro.domain.entities.expense import Expense
from gastoclaro.infrastructure.database.sqlite_database import SQLiteDatabase


class SQLiteExpenseRepository:
    def __init__(self, database: SQLiteDatabase) -> None:
        self._database = database

    def save(self, expense: Expense) -> Expense:
        with self._database.connection() as connection:
            connection.execute(
                """
                INSERT INTO expenses (
                    amount,
                    category,
                    expense_date,
                    description
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    str(expense.amount),
                    expense.category.value,
                    expense.expense_date.isoformat(),
                    expense.description,
                ),
            )

        return expense

    def list_between(
        self,
        start_date: date,
        end_date: date,
    ) -> list[Expense]:
        with self._database.connection() as connection:
            rows = connection.execute(
                """
                SELECT amount, category, expense_date, description
                FROM expenses
                WHERE expense_date BETWEEN ? AND ?
                ORDER BY expense_date DESC, id DESC
                """,
                (
                    start_date.isoformat(),
                    end_date.isoformat(),
                ),
            ).fetchall()

        return [
            Expense(
                amount=Decimal(row["amount"]),
                category=ExpenseCategory(row["category"]),
                expense_date=date.fromisoformat(row["expense_date"]),
                description=row["description"],
            )
            for row in rows
        ]
