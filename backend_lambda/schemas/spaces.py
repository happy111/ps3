from pydantic import BaseModel, Field

from backend.schemas.common import RequestModel


class NewSpace(RequestModel):

    name: str = Field(
        min_length=1,
        max_length=200,
    )

    brand: str = Field(
        min_length=1,
        max_length=200,
    )


class Space(BaseModel):

    space_id: str
    name: str
    brand: str
    created_at: str
    created_by: str
    members: list[str]


class SpacesResponse(BaseModel):

    spaces: list[Space]