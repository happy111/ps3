from unittest.mock import patch

from backend_lambda.core.config import Settings
from backend_lambda.core.database import get_connection


def test_dynamodb_client():

    settings = Settings(
        _env_file=None,
        environment="local",
        auth_mode="demo",
        aws_region="us-east-1",
        dynamodb_endpoint_url=None,
    )

    get_connection.cache_clear()

    try:

        with (
            patch(
                "backend_lambda.core.database.get_settings",
                return_value=settings,
            ),
            patch(
                "backend_lambda.core.database.boto3.client"
            ) as mock_client,
        ):

            client1 = get_connection()
            client2 = get_connection()

            assert client1 is client2

            mock_client.assert_called_once()

            assert (
                mock_client.call_args.kwargs["service_name"]
                == "dynamodb"
            )

            assert (
                mock_client.call_args.kwargs["region_name"]
                == "us-east-1"
            )

    finally:
        get_connection.cache_clear()