from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from rps_arena.application.matches import MatchError, MatchInput, opponent_choice
from rps_arena.domain.game import Choice, Mode
from rps_arena.main import create_app


def test_cors_preflight() -> None:
    with TestClient(create_app(check_database=lambda: True)) as client:
        response = client.options(
            "/api/v1/matches",
            headers={
                "Origin": "http://localhost:5173",
                "Access-Control-Request-Method": "POST",
                "Access-Control-Request-Headers": "idempotency-key,content-type",
            },
        )
        assert response.status_code == 200
        assert response.headers["access-control-allow-origin"] == (
            "http://localhost:5173"
        )
        denied = client.options(
            "/api/v1/matches",
            headers={
                "Origin": "https://untrusted.example",
                "Access-Control-Request-Method": "POST",
            },
        )
        assert denied.status_code == 400
        assert "access-control-allow-origin" not in denied.headers


def test_invalid_participants() -> None:
    player = uuid4()
    for payload in (
        MatchInput(Mode.PVE, player, uuid4()),
        MatchInput(Mode.PVP, player, None),
        MatchInput(Mode.PVP, player, player),
    ):
        with pytest.raises(MatchError) as error:
            payload.validate()
        assert error.value.status == 422


@pytest.mark.parametrize("move", list(Choice))
def test_computer_moves(move: Choice) -> None:
    assert opponent_choice(Mode.PVE, None, lambda: move) == move
    with pytest.raises(MatchError):
        opponent_choice(Mode.PVE, move, lambda: move)
    with pytest.raises(MatchError):
        opponent_choice(Mode.PVP, None, lambda: move)
