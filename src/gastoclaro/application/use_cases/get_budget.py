from gastoclaro.application.dtos.budget_dto import (
    BudgetResponse,
    GetBudgetRequest,
)
from gastoclaro.application.ports.budget_repository import BudgetRepository
from gastoclaro.domain.entities.category import ExpenseCategory


class GetBudgetUseCase:
    def __init__(self, budget_repository: BudgetRepository) -> None:
        self._budget_repository = budget_repository

    def execute(
        self,
        request: GetBudgetRequest,
    ) -> BudgetResponse | None:
        try:
            category = ExpenseCategory(request.category)
        except (ValueError, TypeError) as exc:
            raise ValueError("La categoría del presupuesto no existe.") from exc

        budget = self._budget_repository.get_by_category(category)

        if budget is None:
            return None

        return BudgetResponse(
            category=budget.category.value,
            monthly_amount=budget.monthly_amount,
        )
