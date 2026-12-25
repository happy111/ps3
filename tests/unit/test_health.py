from fastapi.testclient import TestClient

from backend_lambda.app import create_app


client = TestClient(create_app())


def test_health_check():

    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["ok"] is True


def test_agent_not_checked():

    response = client.get("/api/health")

    agents = response.json()["agents"]

    assert agents["behavior_gap"]["reachable"] is None


def test_deep_health_not_implemented():

    response = client.get("/api/health?deep=true")

    assert response.status_code == 501