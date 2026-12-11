# Rock Paper Scissors Arena — Backend

A Python/FastAPI portfolio REST API for local Rock Paper Scissors games.
Register players, select avatars, play against a computer or another local
player, and inspect match history and player statistics. First to two wins
completes a match; draws are recorded without advancing the score.

## Quick start

Requirements: Git, Docker with Linux containers, Docker Compose. The image
uses Python 3.13.18 and uv 0.13.13 with the committed dependency lock.

Windows CMD (copy the environment file only on first installation):

    copy .env.example .env
    docker compose up -d --build --wait
    docker compose exec api python -m alembic upgrade head

On Linux/macOS use `cp` instead of `copy`. API: http://127.0.0.1:8000/docs.
PostgreSQL is exposed locally on port 5433. Compose supplies its internal
connection URL. If changing example database credentials, update that URL
as well. `CORS_ORIGINS` is a JSON array of allowed frontend origins; defaults
allow localhost and 127.0.0.1 on port 5173. No credentials are required by the API.

## Validation

Windows: run `validate.cmd`. It formats source, builds development containers,
checks migrations, starts an isolated test database, runs static analysis and
all tests with a 90% coverage gate, exports OpenAPI and builds production.

For manual checks and clean-install verification see [testing](docs/testing.md).
CI checks the committed OpenAPI contract rather than rewriting it.

## API and frontend

- [Frontend integration guide](docs/frontend-integration.md)
- [Versioned OpenAPI contract](docs/openapi.json)
- [Players and avatars](docs/players-preview.md)
- [Matches](docs/matches.md)
- `/health` checks liveness; `/ready` checks database connectivity.

## Architecture and trade-offs

See [architecture](docs/architecture.md). The modular monolith uses synchronous
SQLAlchemy, transactional writes, PostgreSQL row locks, persistent idempotency
keys and a deterministic game engine. Scores derive from persisted rounds.

## Known limitations and future work

Local demo only: no authentication, authorization, remote multiplayer or
public deployment hardening. CORS is not authentication. Player PATCH uses
last-write-wins. Idempotency keys are retained indefinitely. Match lists use
offset pagination and per-match score queries; statistics aggregate matching
records in memory. For large histories, consider SQL aggregation and keyset
pagination. Readiness checks connectivity, not schema compatibility. The
Starlette/httpx deprecation warning is known. License selection remains with
the repository owner; no open-source license is granted by this candidate.
