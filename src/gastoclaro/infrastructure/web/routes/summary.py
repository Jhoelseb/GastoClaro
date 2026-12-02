from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, Request

from gastoclaro.application.dtos.summary_dto import MonthlySummaryRequest
from gastoclaro.infrastructure.web.presentation import present_api_response
from gastoclaro.infrastructure.web.schemas import MonthlySummarySchema

router = APIRouter(prefix="/api/summary", tags=["Resumen"])


@router.get("/monthly", response_model=MonthlySummarySchema)
def get_monthly_summary(
    request: Request,
    year: Annotated[int, Query(ge=1, le=9999)],
    month: Annotated[int, Query(ge=1, le=12)],
    output_format: Annotated[Literal["json", "text"], Query()] = "json",
):
    try:
        result = request.app.state.summary_controller.get_monthly_summary(
            MonthlySummaryRequest(
                year=year,
                month=month,
            )
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    return present_api_response(result, output_format)
