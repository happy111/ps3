from fastapi import HTTPException
from fastapi.testclient import TestClient

from backend_lambda.app import create_app


def test_not_found():

    app = create_app()

    @app.get("/test-error")
    def test_error():

        raise HTTPException(
            status_code=404,
            detail="Space not found.",
        )

    client = TestClient(app)

    response = client.get("/test-error")

    assert response.status_code == 404

    assert response.json() == {
        "detail": "Space not found."
    }


def test_internal_error():

    app = create_app()

    @app.get("/test-internal")
    def test_error():

        raise RuntimeError("Database failed")

    client = TestClient(app)

    response = client.get("/test-internal")

    assert response.status_code == 500
    assert "Database failed" not in response.text