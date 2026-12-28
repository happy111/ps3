from concurrent.futures import ThreadPoolExecutor
from typing import Any

from boto3.dynamodb.types import TypeDeserializer
from botocore.client import BaseClient
from botocore.exceptions import BotoCoreError, ClientError

from backend_lambda.core.exceptions import FlowError
from backend_lambda.core.logger import get_logger
from backend_lambda.flow.snapshot import SpaceSnapshot


logger = get_logger(__name__)


class SnapshotRepository:

    def __init__(
        self,
        client: BaseClient,
        backend_table: str,
        agent_table: str,
    ) -> None:

        self.client = client
        self.backend_table = backend_table
        self.agent_table = agent_table

    def query_all(
        self,
        table: str,
        partition_key: str,
    ) -> list[dict[str, Any]]:

        deserializer = TypeDeserializer()

        params: dict[str, Any] = {
            "TableName": table,
            "KeyConditionExpression": "PK = :pk",
            "ExpressionAttributeValues": {
                ":pk": {"S": partition_key},
            },
            "ConsistentRead": True,
        }

        items: list[dict[str, Any]] = []

        while True:

            response = self.client.query(**params)

            for item in response.get("Items", []):

                items.append({
                    key: deserializer.deserialize(value)
                    for key, value in item.items()
                })

            last_key = response.get("LastEvaluatedKey")

            if not last_key:
                break

            params["ExclusiveStartKey"] = last_key

        return items

    def load(self, space_id: str) -> SpaceSnapshot:

        pk = f"SPACE#{space_id}"

        try:
            with ThreadPoolExecutor(max_workers=4) as pool:

                backend = pool.submit(
                    self.query_all,
                    self.backend_table,
                    pk,
                )

                behavior_gap = pool.submit(
                    self.query_all,
                    self.agent_table,
                    f"{pk}#AGENT#behavior_gap",
                )

                five_whys = pool.submit(
                    self.query_all,
                    self.agent_table,
                    f"{pk}#AGENT#five_whys",
                )

                red_team = pool.submit(
                    self.query_all,
                    self.agent_table,
                    f"{pk}#AGENT#red_team",
                )

                return SpaceSnapshot(
                    backend=backend.result(),
                    behavior_gap=behavior_gap.result(),
                    five_whys=five_whys.result(),
                    red_team=red_team.result(),
                )

        except (ClientError, BotoCoreError) as exc:

            logger.error(
                "Snapshot retrieval failed: %s",
                type(exc).__name__,
            )

            raise FlowError(
                status_code=503,
                message="Workflow storage is unavailable",
            ) from exc