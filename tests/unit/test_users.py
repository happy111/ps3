import pytest

from typing import Literal

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend_lambda.core.config import (
    Settings,
    get_settings,
)
from backend_lambda.routes.users import router
from backend_lambda.services.users import (
    get_initials,
)


def make_client(
    auth_mode: Literal["demo", "entra"] = "demo",
) -> TestClient:

    app = FastAPI()

    app.include_router(router, prefix="/api")

    app.dependency_overrides[get_settings] = (
        lambda: Settings(
            _env_file=None,
            environment="local",
            auth_mode=auth_mode,
        )
    )

    return TestClient(app)


def test_get_me_success():

    with make_client() as client:
        response = client.get(
            "/api/me",
            headers={"X-Demo-User": "demo-ipst"},
        )

    assert response.status_code == 200
    assert response.json()["role"] == "ipst"
    assert response.json()["id"] == "demo-ipst"


def test_get_me_without_identity():

    with make_client() as client:
        response = client.get("/api/me")

    assert response.status_code == 401


def test_invalid_demo_user():

    with make_client() as client:
        response = client.get(
            "/api/me",
            headers={"X-Demo-User": "unknown"},
        )

    assert response.status_code == 401


def test_list_demo_users():

    with make_client() as client:
        response = client.get("/api/demo-users")

    assert response.status_code == 200
    assert len(response.json()["users"]) == 3


def test_demo_users_disabled():

    with make_client("entra") as client:
        response = client.get("/api/demo-users")

    assert response.status_code == 404


def test_entra_rejects_demo_header():

    with make_client("entra") as client:
        response = client.get(
            "/api/me",
            headers={"X-Demo-User": "demo-ipst"},
        )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "name, expected",
    [
        ("Umesh Samal", "US"),
        ("Umesh", "U"),
        ("Umesh Kumar Samal", "US"),
    ],
)
def test_initials(name: str, expected: str):

    assert get_initials(name) == expected