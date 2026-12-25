from uuid import uuid4
from datetime import datetime, timezone

from fastapi import HTTPException

from backend.models.space import SpaceRecord
from backend.schemas.spaces import NewSpace, Space
from backend.repository.spaces import SpaceRepository
from backend.core.identity import Principal
from backend.core.logger import Logger
from backend.schemas.spaces import (
    NewSpace,
    Space,
    SpacesResponse
)



logger = Logger.get_logger(__name__)


class SpaceService:

    def __init__(
        self,
        repository: SpaceRepository | None,
        demo_spaces: list[SpaceRecord] | None = None,
    ):

        self.repository = repository
        self.demo_spaces = demo_spaces if demo_spaces is not None else []

    def list_spaces(
        self,
        who: Principal,
        ) -> SpacesResponse:
        logger.info("Listing spaces")
        if self.repository is None:
            records = [
                record
                for record in self.demo_spaces
                if who.id in record.members
            ]
        else:
            records = self.repository.list_spaces(
                user_id=who.id,
            )

        spaces = [
            Space.model_validate(record.model_dump())
            for record in records
        ]

        spaces.sort(
            key=lambda space: space.created_at,
            reverse=True,
        )

        logger.info("Listed spaces count=%d", len(spaces))

        return SpacesResponse(
            spaces=spaces
        )




    
    def create_space(
        self,
        payload: NewSpace,
        who: Principal,
    ) -> Space:

        if who.role != "ipst":
            logger.warning("Rejected space creation for non-owner principal")
            raise HTTPException(
                status_code=403,
                detail="Only Strategy owners can create spaces",
            )

        space = SpaceRecord(
            space_id=str(uuid4()),
            name=payload.name,
            brand=payload.brand,
            created_at=datetime.now(
                timezone.utc
            ).isoformat(),
            created_by=who.id,
            members=[who.id],
        )

        if self.repository is None:
            self.demo_spaces.append(space)
            result = space
        else:
            result = self.repository.create(space)

        logger.info("Created space id=%s", result.space_id)

        return Space.model_validate(
            result.model_dump()
        )