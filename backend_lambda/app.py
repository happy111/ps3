from time import perf_counter
from uuid import uuid4

from fastapi import FastAPI, Request, Response
from starlette.middleware.base import RequestResponseEndpoint

from backend_lambda.core.config import get_settings

from backend_lambda.core.exception_handlers import (
    internal_error_response,
    register_exception_handlers,
)

from backend_lambda.core.logger import (
    configure_logging,
    get_logger,
    request_id_var,
)

from backend_lambda.routes.health import router as health_router
from backend_lambda.routes.users import router as users_router
from backend_lambda.routes.spaces import router as spaces_router
logger = get_logger(__name__)


def create_app() -> FastAPI:

    settings = get_settings()

    configure_logging(settings.log_level)

    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
    )

    register_exception_handlers(app)

    @app.middleware("http")
    async def log_requests(
        request: Request,
        call_next: RequestResponseEndpoint,
    ) -> Response:

        request_id = str(uuid4())

        request.state.request_id = request_id

        token = request_id_var.set(request_id)

        started_at = perf_counter()

        error_type: str | None = None

        try:

            try:
                response = await call_next(request)

            except Exception as exc:

                error_type = type(exc).__name__

                response = internal_error_response()

            duration_ms = (
                perf_counter() - started_at
            ) * 1000

            route = request.scope.get("route")

            log_fields = {
                "method": request.method,
                "route": getattr(
                    route, "path", "unmatched"
                ),
                "status_code": response.status_code,
                "duration_ms": round(duration_ms, 2),
            }

            if error_type is not None:
                logger.error(
                    "Request failed",
                    extra={
                        **log_fields,
                        "error_type": error_type,
                    },
                )

            else:
                logger.info(
                    "Request completed",
                    extra=log_fields,
                )

            response.headers["X-Request-ID"] = request_id

            return response

        finally:

            request_id_var.reset(token)

    app.include_router(
        health_router,
        prefix="/api",
    )

    app.include_router(users_router, prefix="/api")
    app.include_router(spaces_router, prefix="/api")
    app.include_router(health_router, prefix="/api")

    return app


app = create_app()
