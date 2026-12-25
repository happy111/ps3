from enum import Enum

from pydantic import BaseModel, ConfigDict


class Role(str, Enum):
    IPST = "ipst"
    INSIGHTS = "insights"
    FUNCTIONAL = "functional"


class RequestModel(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )