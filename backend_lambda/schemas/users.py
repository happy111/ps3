from pydantic import BaseModel

from backend_lambda.schemas.common import Role


class UserView(BaseModel):
    id: str
    name: str
    initials: str
    role: Role
    role_label: str


class DemoUsersResponse(BaseModel):
    users: list[UserView]
    note: str