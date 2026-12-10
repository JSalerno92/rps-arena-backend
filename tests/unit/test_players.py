import pytest
from fastapi.testclient import TestClient

from rps_arena.domain.player import (
    AVATAR_CATALOG,
    AVATARS,
    validate_avatar,
    validate_name,
)
from rps_arena.main import create_app


def test_catalog() -> None:
    with TestClient(create_app(check_database=lambda: True)) as client:
        catalog = client.get("/api/v1/avatars").json()
        assert [item["emoji"] for item in catalog] == list(AVATARS)
        assert len({item["id"] for item in catalog}) == len(AVATAR_CATALOG)
        assert all(item["label"] for item in catalog)


def test_name() -> None:
    assert validate_name(" Alice ") == "Alice"
    with pytest.raises(ValueError):
        validate_name(" ")


def test_invalid_avatar() -> None:
    with pytest.raises(ValueError):
        validate_avatar("invalid")
