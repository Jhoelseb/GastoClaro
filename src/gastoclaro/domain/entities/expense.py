from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from gastoclaro.domain.business_rules import MAX_EXPENSE_AMOUNT
from gastoclaro.domain.entities.category import ExpenseCategory


@dataclass(frozen=True, slots=True)
class Expense:
    amount: Decimal
    category: ExpenseCategory
    expense_date: date
    description: str

    def __post_init__(self):
        try:
            amount = Decimal(str(self.amount))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise ValueError("El monto debe ser un número válido.") from exc

        if not amount.is_finite():
            raise ValueError("El monto debe ser un número finito.")

        if amount <= Decimal("0"):
            raise ValueError("El monto debe ser mayor que cero.")

        if amount > MAX_EXPENSE_AMOUNT:
            raise ValueError(
                f"El monto máximo permitido por gasto es Bs {MAX_EXPENSE_AMOUNT}."
            )

        object.__setattr__(self, "amount", amount)

        try:
            category = ExpenseCategory(self.category)
        except (ValueError, TypeError) as exc:
            raise ValueError("La categoría seleccionada no existe.") from exc

        object.__setattr__(self, "category", category)

        if isinstance(self.expense_date, datetime) or not isinstance(
            self.expense_date, date
        ):
            raise ValueError("La fecha del gasto no es válida.")

        if self.expense_date > date.today():
            raise ValueError("No se permiten gastos con fechas futuras.")

        if not isinstance(self.description, str):
            raise ValueError("La descripción debe ser un texto.")

        description = self.description.strip()

        if not description:
            raise ValueError("La descripción del gasto es obligatoria.")

        object.__setattr__(self, "description", description)
