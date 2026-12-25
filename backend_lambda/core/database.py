from functools import lru_cache

import boto3
from botocore.client import BaseClient
from botocore.config import Config

from backend_lambda.core.config import get_settings
from backend_lambda.core.logger import get_logger


logger = get_logger(__name__)


@lru_cache(maxsize=1)
def get_connection() -> BaseClient:

    settings = get_settings()

    client_config = Config(
        connect_timeout=2,
        read_timeout=3,
        max_pool_connections=10,
        retries={
            "mode": "standard",
            "total_max_attempts": 2,
        },
    )

    logger.info(
        "Initializing DynamoDB client region=%s",
        settings.aws_region,
    )

    return boto3.client(
        service_name="dynamodb",
        region_name=settings.aws_region,
        endpoint_url=settings.dynamodb_endpoint_url,
        config=client_config,
    )