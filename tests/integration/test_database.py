import os

import pytest
from fastapi.testclient import TestClient

from rps_arena.infrastructure.config import Settings
from rps_arena.main import create_app


@pytest.mark.integration
def test_postgres_readiness() -> None:
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL is not configured")

    with TestClient(create_app(Settings(database_url=url))) as client:
        assert client.get("/ready").status_code == 200
