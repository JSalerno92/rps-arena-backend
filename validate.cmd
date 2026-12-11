@echo off
setlocal
cd /d "%~dp0"
docker compose run --rm --no-deps -v "%CD%/src:/app/src" -v "%CD%/tests:/app/tests" -v "%CD%/alembic:/app/alembic" api ruff check --fix --select I001 src tests alembic || exit /b 1
docker compose run --rm --no-deps -v "%CD%/src:/app/src" -v "%CD%/tests:/app/tests" -v "%CD%/alembic:/app/alembic" api ruff format src tests alembic || exit /b 1
docker compose up -d --build --wait || exit /b 1
docker compose exec api python -m alembic upgrade head || exit /b 1
docker compose --profile test up -d --wait test-db || exit /b 1
docker compose exec api ruff check . || exit /b 1
docker compose exec api ruff format --check . || exit /b 1
docker compose exec api mypy || exit /b 1
docker compose exec api uv lock --check || exit /b 1
docker compose exec api python -m alembic current || exit /b 1
docker compose exec api python -m alembic check || exit /b 1
docker compose exec api pytest --cov=rps_arena --cov-report=term-missing --cov-fail-under=90 || exit /b 1
docker compose exec api python -m rps_arena.export_openapi || exit /b 1
docker compose exec api python -m rps_arena.export_openapi --check || exit /b 1
docker build --target production -t rps-arena-backend:0.5.0 . || exit /b 1
echo Validation passed.
