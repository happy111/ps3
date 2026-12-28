from backend_lambda.models.space import SpaceRecord
from backend_lambda.core.exceptions import FlowError


class EmptySpaceRepository:

    def list_spaces(self, user_id: str) -> list[SpaceRecord]:
        return []

    def create(self, space: SpaceRecord) -> SpaceRecord:

        raise FlowError(
            status_code=503,
            message="Space creation requires DynamoDB",
        )

    def get_meta(
            self,
            space_id: str,
        ) -> SpaceRecord | None:

            return None