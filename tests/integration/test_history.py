import os
from concurrent.futures import ThreadPoolExecutor
from typing import Any
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from rps_arena.infrastructure.config import Settings
from rps_arena.infrastructure.models import Base
from rps_arena.main import create_app


def headers() -> dict[str, str]:
    return {"Idempotency-Key": str(uuid4())}


@pytest.mark.integration
def test_history_statistics_and_concurrency() -> None:
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not configured")
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    engine.dispose()
    with TestClient(create_app(Settings(database_url=url))) as client:

        def player() -> str:
            response = client.post(
                "/api/v1/players",
                json={"name": "History", "gender": "other", "avatar": "👶"},
                headers=headers(),
            )
            assert response.status_code == 201
            return str(response.json()["id"])

        one, two = player(), player()
        stats = f"/api/v1/players/{two}/statistics"
        assert client.get(stats).json()["win_percentage"] == 0
        payload = {"mode": "pvp", "player_one_id": one, "player_two_id": two}
        key = headers()

        def create() -> dict[str, Any]:
            response = client.post("/api/v1/matches", json=payload, headers=key)
            assert response.status_code == 201
            return dict(response.json())

        with ThreadPoolExecutor(max_workers=2) as pool:
            first, second = list(pool.map(lambda _: create(), range(2)))
        assert first == second
        assert (
            client.post(
                "/api/v1/matches",
                json={**payload, "player_one_id": two, "player_two_id": one},
                headers=key,
            ).status_code
            == 409
        )
        path = f"/api/v1/matches/{first['id']}/rounds"
        body = {"player_one_choice": "rock", "player_two_choice": "paper"}
        assert client.post(path, json=body, headers=headers()).status_code == 201

        def play() -> int:
            return int(client.post(path, json=body, headers=headers()).status_code)

        with ThreadPoolExecutor(max_workers=2) as pool:
            assert sorted(pool.map(lambda _: play(), range(2))) == [201, 409]
        assert len(client.get(path).json()) == 2
        data = client.get(stats).json()
        assert data["won_matches"] == 1
        assert data["won_rounds"] == 2
        assert data["move_distribution"]["paper"] == 2
        assert data["win_percentage"] == 100
        assert client.get(stats, params={"mode": "pve"}).json()["total_matches"] == 0
        assert (
            client.get(
                "/api/v1/matches",
                params={
                    "player_id": two,
                    "mode": "pvp",
                    "status": "completed",
                    "limit": 1,
                },
            ).json()[0]["id"]
            == first["id"]
        )
        assert (
            client.get("/api/v1/matches", params={"player_id": two, "offset": 1}).json()
            == []
        )
