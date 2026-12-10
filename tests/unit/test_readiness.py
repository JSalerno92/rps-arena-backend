from fastapi.testclient import TestClient

from rps_arena.main import create_app


def test_ready_when_database_is_available() -> None:
    with TestClient(create_app(check_database=lambda: True)) as client:
        response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_unavailable_database_does_not_affect_liveness() -> None:
    with TestClient(create_app(check_database=lambda: False)) as client:
        response = client.get("/ready")
        health = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"status": "not_ready"}
    assert health.status_code == 200
