from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from backend_lambda.core.exceptions import FlowError


async def flow_error_handler(
    request: Request,
    exc: FlowError,
) -> JSONResponse:

    detail: str | dict[str, str | list[str]]

    if exc.missing is not None:

        detail = {
            "message": exc.message,
            "missing": exc.missing,
        }

    else:

        detail = exc.message

    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": detail},
    )


def internal_error_response() -> JSONResponse:

    return JSONResponse(
        status_code=500,
        content={
            "detail": (
                "Something went wrong on our side. "
                "Try again."
            )
        },
    )


def register_exception_handlers(
    app: FastAPI,
) -> None:

    app.add_exception_handler(
        FlowError,
        flow_error_handler,
    )