from datetime import datetime, timezone
from uuid import uuid4

from backend_lambda.core.exceptions import FlowError
from backend_lambda.core.identity import Principal
from backend_lambda.core.logger import get_logger
from backend_lambda.models.space import SpaceRecord
from backend_lambda.repository.memory import EmptySpaceRepository
from backend_lambda.repository.spaces import SpaceRepository
from backend_lambda.schemas.common import Role
from backend_lambda.schemas.spaces import NewSpace, Space, SpacesResponse


logger = get_logger(__name__)


class SpaceService:

    def __init__(
        self,
        repository: SpaceRepository | EmptySpaceRepository,
    ) -> None:

        self.repository = repository

    def create_space(
        self,
        payload: NewSpace,
        who: Principal,
    ) -> Space:

        if who.role != Role.IPST:

            raise FlowError(
                status_code=403,
                message="Only Strategy owners can create spaces",
            )

        record = SpaceRecord(
            space_id=str(uuid4()),
            name=payload.name,
            brand=payload.brand,
            created_at=datetime.now(timezone.utc).isoformat(),
            created_by=who.id,
            members=[who.id],
            flow_version=0,
        )

        result = self.repository.create(record)

        logger.info(
            "Space created: %s",
            result.space_id,
        )

        return Space.model_validate(result.model_dump())

    def list_spaces(
        self,
        who: Principal,
    ) -> SpacesResponse:

        records = self.repository.list_spaces(
            user_id=who.id,
        )

        spaces = [
            Space.model_validate(record.model_dump())
            for record in records
            if who.id in record.members
        ]

        spaces.sort(
            key=lambda space: space.created_at,
            reverse=True,
        )

        logger.info(
            "Listed spaces count=%d",
            len(spaces),
        )

        return SpacesResponse(spaces=spaces)


    def require_space(
    self,
    space_id: str,
    who: Principal,
    ) -> SpaceRecord:

        record = self.repository.get_meta(space_id)

        if record is None:

            raise FlowError(
                status_code=404,
                message="Space not found",
            )

        if who.id not in record.members:

            logger.warning("Space access denied")

            raise FlowError(
                status_code=403,
                message="You are not a member of this space",
            )

        return record