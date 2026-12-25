"""User model definitions."""

from pydantic import BaseModel


class UserView(BaseModel):
    id: str
    name: str
    initials: str
    role: str
    role_label: str


class DemoUsersResponse(BaseModel):
    users: list[UserView]
    note: str