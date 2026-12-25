import pytest

from fastapi import HTTPException

from backend_lambda.core.identity import (
    get_demo_principal,
    principal_from_claims,
    resolve_role,
)
from backend_lambda.schemas.common import Role


def test_valid_demo_user():

    principal = get_demo_principal("demo-ipst")

    assert principal.id == "demo-ipst"
    assert principal.role == Role.IPST


def test_invalid_demo_user():

    with pytest.raises(HTTPException) as exc:
        get_demo_principal("unknown-user")

    assert exc.value.status_code == 401


def test_valid_claims():

    claims = {
        "oid": "12345",
        "name": "Umesh",
        "roles": ["ipst"],
    }

    principal = principal_from_claims(claims)

    assert principal.id == "12345"
    assert principal.role == Role.IPST


def test_missing_claims():

    with pytest.raises(HTTPException) as exc:
        principal_from_claims({})

    assert exc.value.status_code == 401


def test_unsupported_role():

    with pytest.raises(HTTPException) as exc:
        resolve_role(["admin"])

    assert exc.value.status_code == 403


def test_multiple_roles():

    with pytest.raises(HTTPException) as exc:
        resolve_role(["ipst", "insights"])

    assert exc.value.status_code == 403


@pytest.mark.parametrize(
    "roles",
    [
        ["ipst"],
        "ipst",
        "[ipst]",
        '["ipst"]',
    ],
)
def test_role_formats(roles):

    assert resolve_role(roles) == Role.IPST