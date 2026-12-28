from typing import Any

from boto3.dynamodb.types import TypeDeserializer, TypeSerializer
from botocore.client import BaseClient
from botocore.exceptions import BotoCoreError, ClientError

from backend_lambda.core.exceptions import FlowError
from backend_lambda.core.logger import get_logger
from backend_lambda.models.space import SpaceRecord

logger = get_logger(__name__)


class SpaceRepository:

    def __init__(
        self,
        client: BaseClient,
        table_name: str,
    ) -> None:

        self.client = client
        self.table_name = table_name
        self.deserializer = TypeDeserializer()
        self.serializer = TypeSerializer()

    def create(self, space: SpaceRecord) -> SpaceRecord:

        partition_key = f"SPACE#{space.space_id}"

        items: list[dict[str, Any]] = [
            {
                "PK": partition_key,
                "SK": "META",
                **space.model_dump(),
            }
        ]

        for user_id in space.members:

            items.append(
                {
                    "PK": partition_key,
                    "SK": f"MEMBER#{user_id}",
                    "gsi1pk": f"USER#{user_id}",
                    "gsi1sk": partition_key,
                }
            )

        transaction_items = [
            {
                "Put": {
                    "TableName": self.table_name,
                    "Item": {
                        key: self.serializer.serialize(value)
                        for key, value in item.items()
                    },
                    "ConditionExpression": "attribute_not_exists(PK)",
                }
            }
            for item in items
        ]

        try:
            self.client.transact_write_items(
                TransactItems=transaction_items,
                ClientRequestToken=space.space_id,
            )

            return space

        except ClientError as exc:

            code = exc.response["Error"]["Code"]

            reasons = exc.response.get("CancellationReasons") or []

            if (
                code == "TransactionCanceledException"
                and any(
                    reason.get("Code") == "ConditionalCheckFailed"
                    for reason in reasons
                )
            ):
                raise FlowError(
                    status_code=409,
                    message="Space creation conflict",
                ) from exc

            logger.error("Space creation failed: %s", code)

            raise FlowError(
                status_code=503,
                message="Space storage is unavailable",
            ) from exc

        except BotoCoreError as exc:

            logger.error(
                "Space storage error: %s",
                type(exc).__name__,
            )

            raise FlowError(
                status_code=503,
                message="Space storage is unavailable",
            ) from exc

    def list_spaces(self, user_id: str) -> list[SpaceRecord]:

        params: dict[str, Any] = {
            "TableName": self.table_name,
            "IndexName": "gsi1",
            "KeyConditionExpression": (
                "gsi1pk = :user "
                "AND begins_with(gsi1sk, :space)"
            ),
            "ExpressionAttributeValues": {
                ":user": {"S": f"USER#{user_id}"},
                ":space": {"S": "SPACE#"},
            },
        }

        logger.info("Listing spaces for user_id: %s", params)

        records: list[SpaceRecord] = []

        try:
            while True:
                response = self.client.query(**params)

                for item in response.get("Items", []):

                    result = self.client.get_item(
                        TableName=self.table_name,
                        Key={
                            "PK": item["PK"],
                            "SK": {"S": "META"},
                        },
                        ConsistentRead=True,
                    )

                    metadata = result.get("Item")

                    if metadata:
                        data = {
                            key: self.deserializer.deserialize(value)
                            for key, value in metadata.items()
                        }

                        records.append(
                            SpaceRecord.model_validate(data)
                        )

                last_key = response.get("LastEvaluatedKey")

                if not last_key:
                    break

                params["ExclusiveStartKey"] = last_key

            return records

        except (ClientError, BotoCoreError) as exc:

            logger.error(
                "Space storage read failed: %s",
                type(exc).__name__,
            )

            raise FlowError(
                status_code=503,
                message="Space storage is unavailable",
            ) from exc


    def get_meta(
        self,
        space_id: str,
        ) -> SpaceRecord | None:

        try:
            response = self.client.get_item(
                TableName=self.table_name,
                Key={
                    "PK": {"S": f"SPACE#{space_id}"},
                    "SK": {"S": "META"},
                },
                ConsistentRead=True,
            )

            item = response.get("Item")

            if not item:
                return None

            data = {
                key: self.deserializer.deserialize(value)
                for key, value in item.items()
            }

            return SpaceRecord.model_validate(data)

        except (ClientError, BotoCoreError) as exc:

            logger.error(
                "Space retrieval failed: %s",
                type(exc).__name__,
            )

            raise FlowError(
                status_code=503,
                message="Space storage is unavailable",
            ) from exc