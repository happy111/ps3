from fastapi import Depends
from backend_lambda.core.logger import get_logger
from backend_lambda.core.config import Settings, get_settings
from backend_lambda.core.database import get_connection
from backend_lambda.core.exceptions import FlowError
from backend_lambda.repository.spaces import SpaceRepository
from backend_lambda.repository.memory import EmptySpaceRepository
from backend_lambda.services.spaces import SpaceService

from dataclasses import dataclass
from uuid import UUID

from backend_lambda.core.identity import (
    Principal,
    current_principal,
)
from backend_lambda.models.space import SpaceRecord

logger = get_logger(__name__)

def get_space_service(
    settings: Settings = Depends(get_settings),
) -> SpaceService:

    logger.info("Getting SpaceService for environment: %s", settings.environment)

    # Local environment: no DynamoDB connection
    if settings.environment == "local":
        return SpaceService(EmptySpaceRepository())

    # Other environments: use DynamoDB
    if not settings.backend_state_table_name:
        raise FlowError(
            status_code=500,
            message="Space storage is not configured",
        )

    logger.info("Initializing SpaceRepository with table: %s", settings.backend_state_table_name)
    repository = SpaceRepository(
        client=get_connection(),
        table_name=settings.backend_state_table_name,
    )

    return SpaceService(repository)


@dataclass(frozen=True)
class SpaceAccess:
    space: SpaceRecord
    who: Principal


def space_access(
    space_id: UUID,
    who: Principal = Depends(current_principal),
    service: SpaceService = Depends(get_space_service),
) -> SpaceAccess:

    record = service.require_space(
        space_id=str(space_id),
        who=who,
    )

    return SpaceAccess(
        space=record,
        who=who,
    )