from dataclasses import dataclass
from decimal import Decimal, InvalidOperation

from gastoclaro.domain.entities.category import ExpenseCategory


@dataclass(frozen=True, slots=True)
class Budget:
    category: ExpenseCategory
    monthly_amount: Decimal

    def __post_init__(self):
        try:
            amount = Decimal(str(self.monthly_amount))
        except (InvalidOperation, ValueError, TypeError) as exc:
            raise ValueError("El presupuesto debe ser un número válido.") from exc

        if not amount.is_finite() or amount <= Decimal("0"):
            raise ValueError("El presupuesto mensual debe ser mayor que cero.")

        object.__setattr__(self, "monthly_amount", amount)

        try:
            category = ExpenseCategory(self.category)
        except (ValueError, TypeError) as exc:
            raise ValueError("La categoría del presupuesto no existe.") from exc

        object.__setattr__(self, "category", category)
