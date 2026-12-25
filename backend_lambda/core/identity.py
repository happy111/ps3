import json
from dataclasses import dataclass
from typing import Any

from fastapi import Depends, HTTPException, Request

from backend_lambda.core.config import Settings, get_settings
from backend_lambda.core.logger import get_logger
from backend_lambda.schemas.common import Role


logger = get_logger(__name__)


@dataclass(frozen=True)
class Principal:
    id: str
    name: str
    role: Role


DEMO_USERS = {
    "demo-ipst": Principal(
        id="demo-ipst",
        name="Demo Strategy Owner",
        role=Role.IPST,
    ),
    "demo-insights": Principal(
        id="demo-insights",
        name="Demo Insights Lead",
        role=Role.INSIGHTS,
    ),
    "demo-functional": Principal(
        id="demo-functional",
        name="Demo Functional Owner",
        role=Role.FUNCTIONAL,
    ),
}


def get_demo_principal(user_id: str | None) -> Principal:
    logger.warning("Looking up demo principal for user_id: %s", user_id)
    principal = DEMO_USERS.get(user_id) if user_id else None

    if principal is None:
        logger.warning("Invalid or missing demo user")

        raise HTTPException(
            status_code=401,
            detail="Invalid or missing demo user",
        )

    return principal


def extract_claims(request: Request) -> dict[str, Any]:

    try:
        claims = request.scope["aws.event"][
            "requestContext"
        ]["authorizer"]["jwt"]["claims"]

    except (KeyError, TypeError):
        return {}

    return claims if isinstance(claims, dict) else {}


def resolve_role(raw_roles: Any) -> Role:

    if isinstance(raw_roles, str):
        raw_roles = raw_roles.strip()

        if raw_roles.startswith("[") and raw_roles.endswith("]"):
            try:
                raw_roles = json.loads(raw_roles)
            except json.JSONDecodeError:
                raw_roles = raw_roles[1:-1].split()
        else:
            raw_roles = [raw_roles]

    if not isinstance(raw_roles, list):
        raw_roles = []

    supported_roles: set[Role] = set()

    for value in raw_roles:
        if isinstance(value, str):
            try:
                supported_roles.add(Role(value))
            except ValueError:
                continue

    if len(supported_roles) != 1:
        logger.warning("Missing or ambiguous user role")

        raise HTTPException(
            status_code=403,
            detail="User does not have a supported single role",
        )

    return next(iter(supported_roles))


def principal_from_claims(
    claims: dict[str, Any],
) -> Principal:

    user_id = claims.get("oid")
    name = claims.get("name")

    if (
        not isinstance(user_id, str)
        or not user_id.strip()
        or not isinstance(name, str)
        or not name.strip()
    ):
        logger.warning("Required identity claims are missing")

        raise HTTPException(
            status_code=401,
            detail="Required identity claims are missing",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return Principal(
        id=user_id,
        name=name,
        role=resolve_role(claims.get("roles")),
    )


def current_principal(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> Principal:
    logger.warning("Resolving current principal for request",
                 extra={"request": request, "settings": settings})
    if is_local_demo(request, settings):
        return get_demo_principal(
            request.headers.get("X-Demo-User")
        )

    return principal_from_claims(
        extract_claims(request)
    )

def is_local_demo(
    request: Request,
    settings: Settings,
) -> bool:

    return (
        settings.environment == "local"
        and settings.auth_mode == "demo"
        and "aws.event" not in request.scope
    )