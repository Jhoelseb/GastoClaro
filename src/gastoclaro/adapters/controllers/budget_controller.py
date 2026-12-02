from gastoclaro.application.dtos.budget_dto import (
    BudgetResponse,
    GetBudgetRequest,
    SaveBudgetRequest,
)
from gastoclaro.application.use_cases.get_budget import GetBudgetUseCase
from gastoclaro.application.use_cases.set_budget import SetBudgetUseCase


class BudgetController:
    def __init__(
        self,
        set_budget_use_case: SetBudgetUseCase,
        get_budget_use_case: GetBudgetUseCase,
    ) -> None:
        self._set_budget = set_budget_use_case
        self._get_budget = get_budget_use_case

    def save_budget(
        self,
        request: SaveBudgetRequest,
    ) -> BudgetResponse:
        return self._set_budget.execute(request)

    def get_budget(
        self,
        request: GetBudgetRequest,
    ) -> BudgetResponse | None:
        return self._get_budget.execute(request)
