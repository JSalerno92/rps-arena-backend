from fastapi.testclient import TestClient

from rps_arena.main import create_app


def test_health_returns_ok() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_health_rejects_post_requests() -> None:
    with TestClient(create_app()) as client:
        response = client.post("/health")

    assert response.status_code == 405


def test_unknown_route_returns_not_found() -> None:
    with TestClient(create_app()) as client:
        response = client.get("/unknown")

    assert response.status_code == 404
