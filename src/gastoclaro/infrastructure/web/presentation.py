import json
from typing import Literal

from fastapi.responses import PlainTextResponse

from gastoclaro.adapters.presenters.output_presenter import OutputPresenter

_presenter = OutputPresenter()


def present_api_response(
    data,
    output_format: Literal["json", "text"] = "json",
    status_code: int = 200,
):
    if output_format == "text":
        return PlainTextResponse(
            content=_presenter.to_text(data),
            status_code=status_code,
        )

    return json.loads(_presenter.to_json(data))
