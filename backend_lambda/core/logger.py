import json
import logging

from contextvars import ContextVar
from datetime import datetime, timezone


request_id_var: ContextVar[str] = ContextVar(
    "request_id",
    default="-",
)


class JsonFormatter(logging.Formatter):

    def format(
        self,
        record: logging.LogRecord,
    ) -> str:

        log_data = {
            "timestamp": datetime.fromtimestamp(
                record.created,
                tz=timezone.utc,
            ).isoformat(),

            "level": record.levelname,
            "logger": record.name,
            "request_id": request_id_var.get(),
            "message": record.getMessage(),
        }

        fields = (
            "method",
            "route",
            "status_code",
            "duration_ms",
            "error_type",
        )

        for field in fields:
            if hasattr(record, field):
                log_data[field] = getattr(record, field)

        return json.dumps(
            log_data,
            ensure_ascii=False,
        )


def configure_logging(level: str = "INFO") -> None:

    logger = logging.getLogger("backend")

    logger.setLevel(level)

    if not logger.handlers:

        handler = logging.StreamHandler()

        handler.setFormatter(JsonFormatter())

        logger.addHandler(handler)

    logger.propagate = False


def get_logger(name: str) -> logging.Logger:

    return logging.getLogger(name)