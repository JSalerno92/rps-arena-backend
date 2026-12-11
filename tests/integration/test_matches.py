import os
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine

from rps_arena.domain.game import Choice
from rps_arena.infrastructure.config import Settings
from rps_arena.infrastructure.models import Base
from rps_arena.main import create_app


@pytest.mark.integration
@pytest.mark.parametrize("mode", ["pve", "pvp"])
def test_match_lifecycle(mode: str) -> None:
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not configured")
    engine = create_engine(url)
    Base.metadata.create_all(engine)
    try:
        with TestClient(
            create_app(Settings(database_url=url), generate_choice=lambda: Choice.ROCK)
        ) as client:

            def headers() -> dict[str, str]:
                return {"Idempotency-Key": str(uuid4())}

            def player() -> str:
                response = client.post(
                    "/api/v1/players",
                    json={"name": "Player", "gender": "other", "avatar": "👶"},
                    headers=headers(),
                )
                assert response.status_code == 201
                return str(response.json()["id"])

            payload = {"mode": mode, "player_one_id": player()}
            if mode == "pvp":
                payload["player_two_id"] = player()
            key = headers()
            response = client.post("/api/v1/matches", json=payload, headers=key)
            assert response.status_code == 201
            original = response.json()
            path = f"/api/v1/matches/{original['id']}"
            assert (
                client.post("/api/v1/matches", json=payload, headers=key).json()
                == original
            )
            for move in ("rock", "paper", "paper"):
                body = {"player_one_choice": move}
                if mode == "pvp":
                    body["player_two_choice"] = "rock"
                round_key = headers()
                response = client.post(path + "/rounds", json=body, headers=round_key)
                assert response.status_code == 201
                assert (
                    client.post(path + "/rounds", json=body, headers=round_key).json()
                    == response.json()
                )
            assert client.get(path).json()["winner"] == "player_one"
            assert len(client.get(path + "/rounds").json()) == 3
            assert (
                client.post(path + "/rounds", json=body, headers=headers()).status_code
                == 409
            )
    finally:
        engine.dispose()
