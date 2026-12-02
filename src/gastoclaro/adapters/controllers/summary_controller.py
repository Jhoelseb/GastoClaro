from gastoclaro.application.dtos.summary_dto import (
    MonthlySummaryRequest,
    MonthlySummaryResponse,
)
from gastoclaro.application.use_cases.get_monthly_summary import (
    GetMonthlySummaryUseCase,
)


class SummaryController:
    def __init__(
        self,
        get_monthly_summary_use_case: GetMonthlySummaryUseCase,
    ) -> None:
        self._get_monthly_summary = get_monthly_summary_use_case

    def get_monthly_summary(
        self,
        request: MonthlySummaryRequest,
    ) -> MonthlySummaryResponse:
        return self._get_monthly_summary.execute(request)
