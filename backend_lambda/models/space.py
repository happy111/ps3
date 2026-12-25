from pydantic import BaseModel, Field


class SpaceRecord(BaseModel):

    space_id: str
    name: str
    brand: str
    created_at: str
    created_by: str

    members: list[str] = Field(
        default_factory=list
    )

    flow_version: int = Field(
        default=0,
        ge=0,
    )