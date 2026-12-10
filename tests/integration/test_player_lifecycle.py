import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from rps_arena.infrastructure.config import Settings
from rps_arena.infrastructure.models import Base
from rps_arena.main import create_app


@pytest.mark.integration
def test_player_lifecycle() -> None:
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not configured")
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    try:
        with TestClient(create_app(Settings(database_url=url))) as client:
            headers = {"Idempotency-Key": str(uuid4())}
            payload = {"name": " Alice ", "gender": "female", "avatar": "👶"}
            response = client.post("/api/v1/players", json=payload, headers=headers)
            assert response.status_code == 201
            original = response.json()
            path = f"/api/v1/players/{original['id']}"
            assert client.get(path).json()["name"] == "Alice"
            assert client.patch(path, json={"name": "Bob"}).json()["name"] == "Bob"
            assert (
                client.post("/api/v1/players", json=payload, headers=headers).json()
                == original
            )
            assert (
                client.post(
                    "/api/v1/players", json=payload | {"name": "Other"}, headers=headers
                ).status_code
                == 409
            )
            assert client.get("/api/v1/players?limit=1").status_code == 200
            assert client.patch(path, json={"name": None}).status_code == 422
            assert client.get(f"/api/v1/players/{uuid4()}").status_code == 404
    finally:
        engine.dispose()


@pytest.mark.integration
def test_concurrent_player_creation() -> None:
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    from sqlalchemy import func, select

    from rps_arena.infrastructure.models import PlayerRecord

    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not configured")
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    name = str(uuid4())
    headers = {"Idempotency-Key": str(uuid4())}
    payload = {"name": name, "gender": "other", "avatar": "👶"}
    barrier = Barrier(2)
    try:
        with TestClient(create_app(Settings(database_url=url))) as client:

            def create() -> tuple[int, str]:
                barrier.wait(timeout=10)
                response = client.post("/api/v1/players", json=payload, headers=headers)
                return response.status_code, str(response.json()["id"])

            with ThreadPoolExecutor(max_workers=2) as pool:
                first = pool.submit(create)
                second = pool.submit(create)
                a, b = first.result(timeout=20), second.result(timeout=20)
            assert a == b
            assert a[0] == 201
        with engine.connect() as connection:
            count = connection.scalar(
                select(func.count())
                .select_from(PlayerRecord)
                .where(PlayerRecord.name == name)
            )
            assert count == 1
    finally:
        engine.dispose()
