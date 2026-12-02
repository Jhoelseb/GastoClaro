from datetime import date
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, Request, status

from gastoclaro.application.dtos.expense_dto import (
    CreateExpenseRequest,
    ListExpensesRequest,
)
from gastoclaro.infrastructure.web.presentation import present_api_response
from gastoclaro.infrastructure.web.schemas import (
    ExpenseCreateSchema,
    ExpenseResponseSchema,
)

router = APIRouter(prefix="/api/expenses", tags=["Gastos"])


@router.post(
    "",
    response_model=ExpenseResponseSchema,
    status_code=status.HTTP_201_CREATED,
)
def create_expense(
    payload: ExpenseCreateSchema,
    request: Request,
    output_format: Annotated[Literal["json", "text"], Query()] = "json",
):
    try:
        result = request.app.state.expense_controller.create_expense(
            CreateExpenseRequest(
                amount=payload.amount,
                category=payload.category,
                expense_date=payload.expense_date,
                description=payload.description,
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


@router.get("", response_model=list[ExpenseResponseSchema])
def list_expenses(
    request: Request,
    start_date: Annotated[date, Query()],
    end_date: Annotated[date, Query()],
    category: Annotated[str | None, Query()] = None,
    output_format: Annotated[Literal["json", "text"], Query()] = "json",
):
    try:
        results = request.app.state.expense_controller.list_expenses(
            ListExpensesRequest(
                start_date=start_date,
                end_date=end_date,
                category=category,
            )
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc

    return present_api_response(results, output_format)
