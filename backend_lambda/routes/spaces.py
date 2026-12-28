from fastapi import APIRouter, Depends, status

from backend_lambda.core.identity import (
    Principal,
    current_principal,
)
from backend_lambda.routes.dependencies import get_space_service
from backend_lambda.schemas.spaces import NewSpace, Space, SpacesResponse
from backend_lambda.services.spaces import SpaceService


router = APIRouter(
    prefix="/spaces",
    tags=["Spaces"],
)


@router.post(
    "",
    response_model=Space,
    status_code=status.HTTP_201_CREATED,
)
def create_space(
    payload: NewSpace,
    who: Principal = Depends(current_principal),
    service: SpaceService = Depends(get_space_service),
) -> Space:

    return service.create_space(payload, who)


@router.get("", response_model=SpacesResponse)
def list_spaces(
    who: Principal = Depends(current_principal),
    service: SpaceService = Depends(get_space_service),
) -> SpacesResponse:

    return service.list_spaces(who)