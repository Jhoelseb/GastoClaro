from gastoclaro.application.dtos.budget_dto import (
    BudgetResponse,
    SaveBudgetRequest,
)
from gastoclaro.application.ports.budget_repository import BudgetRepository
from gastoclaro.domain.entities.budget import Budget


class SetBudgetUseCase:
    def __init__(self, budget_repository: BudgetRepository) -> None:
        self._budget_repository = budget_repository

    def execute(self, request: SaveBudgetRequest) -> BudgetResponse:
        budget = Budget(
            category=request.category,
            monthly_amount=request.monthly_amount,
        )

        saved_budget = self._budget_repository.save(budget)

        return BudgetResponse(
            category=saved_budget.category.value,
            monthly_amount=saved_budget.monthly_amount,
        )
