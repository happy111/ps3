from typing import Literal

from pydantic import BaseModel

from backend_lambda.models.step import StepKind, StepStatus
from backend_lambda.schemas.common import Role
from backend_lambda.schemas.spaces import Space
from backend_lambda.schemas.users import UserView


class Progress(BaseModel):

    released: int
    total: int


class StepView(BaseModel):

    key: str
    name: str
    kind: StepKind
    owner: Role
    status: StepStatus
    waiting_on: list[str]

    can_act: bool
    can_decide: bool


class TaskView(BaseModel):

    step: str
    title: str
    role: Role
    kind: Literal["act", "decide"]
    mine: bool


class PilotState(BaseModel):

    space: Space
    me: UserView

    progress: Progress
    steps: list[StepView]
    tasks: list[TaskView]

    my_task_count: int
    next: str