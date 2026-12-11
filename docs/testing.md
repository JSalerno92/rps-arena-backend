# Testing and release verification

Run `validate.cmd` from Windows CMD, or use the following commands after
starting the development API and the test database:

```sh
docker compose --profile test up -d --wait test-db
docker compose exec api ruff check .
docker compose exec api ruff format --check .
docker compose exec api mypy
docker compose exec api uv lock --check
docker compose exec api python -m alembic upgrade head
docker compose exec api python -m alembic check
docker compose exec api pytest --cov=rps_arena --cov-report=term-missing --cov-fail-under=90
docker compose exec api python -m rps_arena.export_openapi --check
docker build --target production -t rps-arena-backend:0.5.0 .
```

Integration tests use TEST_DATABASE_URL, never point it at valuable data.
The test service uses temporary storage. To verify migrations from scratch,
stop and remove only the test-db container, restart it, then run Alembic with
DATABASE_URL set to the test service URL before running tests. Do not remove
production or development volumes. CI starts a fresh PostgreSQL service and
runs migrations before tests. Verify CI after pushing the release branch.

Coverage includes branches. Tests cover game outcomes, match lifecycle,
concurrent creation and completion, history, statistics and CORS. Coverage
is not a substitute for reviewing untested error paths. The release is a
candidate until the target environment and remote CI pass.
