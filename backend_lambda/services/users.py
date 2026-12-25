from backend_lambda.core.identity import Principal
from backend_lambda.schemas.common import Role
from backend_lambda.schemas.users import UserView


ROLE_LABELS = {
    Role.IPST: "Strategy owner",
    Role.INSIGHTS: "Insights lead",
    Role.FUNCTIONAL: "Functional strategy owner",
}


def get_initials(name: str) -> str:

    parts = name.split()

    if not parts:
        return ""

    if len(parts) == 1:
        return parts[0][0].upper()

    return (parts[0][0] + parts[-1][0]).upper()


def get_user_view(principal: Principal) -> UserView:

    return UserView(
        id=principal.id,
        name=principal.name,
        initials=get_initials(principal.name),
        role=principal.role,
        role_label=ROLE_LABELS[principal.role],
    )