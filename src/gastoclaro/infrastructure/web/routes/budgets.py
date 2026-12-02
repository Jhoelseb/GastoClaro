from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, Request, status

from gastoclaro.application.dtos.budget_dto import (
    GetBudgetRequest,
    SaveBudgetRequest,
)
from gastoclaro.infrastructure.web.presentation import present_api_response
from gastoclaro.infrastructure.web.schemas import (
    BudgetCreateSchema,
    BudgetResponseSchema,
)

router = APIRouter(prefix="/api/budgets", tags=["Presupuestos"])


@router.post(
    "",
    response_model=BudgetResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def save_budget(
    payload: BudgetCreateSchema,
    request: Request,
    output_format: Annotated[Literal["json", "text"], Query()] = "json",
):
    try:
        result = request.app.state.budget_controller.save_budget(
            SaveBudgetRequest(
                category=payload.category,
                monthly_amount=payload.monthly_amount,
            )
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return present_api_response(
        result,
        output_format,
        status.HTTP_201_CREATED,
    )


@router.get("/{category}", response_model=BudgetResponseSchema)
def get_budget(
    category: str,
    request: Request,
    output_format: Annotated[Literal["json", "text"], Query()] = "json",
):
    try:
        result = request.app.state.budget_controller.get_budget(
            GetBudgetRequest(category=category)
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No existe un presupuesto para esta categoría.",
        )

    return present_api_response(result, output_format)
