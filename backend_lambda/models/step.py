from enum import Enum

from pydantic import BaseModel, Field

from backend_lambda.schemas.common import Role


class StepStatus(str, Enum):

    WAITING = "waiting"
    READY = "ready"
    IN_PROGRESS = "in_progress"
    AT_GATE = "at_gate"
    RELEASED = "released"
    STALE = "stale"


class StepKind(str, Enum):

    HUMAN = "human"
    AGENT = "agent"
    CHOICE = "choice"


class StepDefinition(BaseModel):

    key: str
    name: str
    kind: StepKind
    owner: Role
    requires: list[str] = Field(default_factory=list)
    decider: Role | None = None
    later: bool = False