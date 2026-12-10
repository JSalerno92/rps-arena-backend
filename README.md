# Rock Paper Scissors Arena — Backend

A REST API portfolio project built with Python and FastAPI.

## Requirements

Git, Docker Desktop with Linux containers, and Docker Compose.
The container uses Python 3.13.18 and uv 0.13.13.

## Installation (Windows CMD)

    copy .env.example .env
    docker compose up -d --build --wait
    docker compose exec api python -m alembic upgrade head

On Linux/macOS use `cp` instead of `copy`. Preserve an existing `.env`.
The lockfile is committed; builds use `uv sync --locked`.

## API

- GET /health: process liveness.
- GET /ready: database connectivity (200 or 503).
- Swagger UI: http://127.0.0.1:8000/docs
- OpenAPI: http://127.0.0.1:8000/openapi.json

## Checks

    docker compose exec api ruff check .
    docker compose exec api ruff format --check .
    docker compose exec api mypy
    docker compose exec api pytest -m "not integration" -o cache_dir=/tmp/pytest-cache
    docker compose --profile test up -d --wait test-db
    docker compose exec api pytest -m integration -o cache_dir=/tmp/pytest-cache
    docker build --target production -t rps-arena-backend:local .

The test database is separate from development data and uses temporary storage.
The development image includes quality tools; production excludes them.

## Architecture and limitations

See [architecture](docs/architecture.md). Players and avatars are supported; game logic is not yet implemented.
Readiness checks connectivity, not schema compatibility. The baseline
migration intentionally contains no business tables. Local credentials are
examples only. No authentication or public deployment is supported.
Docker builds, CI, static analysis and PostgreSQL integration require target
validation. License selection is pending.

Coverage can be collected with `docker compose exec -e COVERAGE_FILE=/tmp/.coverage api pytest --cov=rps_arena --cov-report=term-missing -o cache_dir=/tmp/pytest-cache` after starting the test database.

### Players and avatars (0.2.0)

Run `docker compose exec api python -m alembic upgrade head` before using
player endpoints. See `docs/players-preview.md` for the current contract.
