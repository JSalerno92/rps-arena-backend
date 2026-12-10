FROM python:3.13.18-slim AS base
COPY --from=ghcr.io/astral-sh/uv:0.13.13 /uv /usr/local/bin/uv
WORKDIR /app
ENV RUFF_CACHE_DIR=/tmp/ruff-cache PATH="/app/.venv/bin:${PATH}" PYTHONPATH=/app/src PYTHONDONTWRITEBYTECODE=1
COPY pyproject.toml uv.lock README.md ./
COPY src ./src
COPY alembic ./alembic
COPY alembic.ini ./
RUN useradd --create-home arena

FROM base AS development
ENV COVERAGE_FILE=/tmp/.coverage MYPY_CACHE_DIR=/tmp/mypy-cache PYTEST_ADDOPTS="-o cache_dir=/tmp/pytest-cache"
RUN uv sync --locked
COPY tests ./tests
COPY docs ./docs
USER arena
CMD ["python", "-m", "uvicorn", "rps_arena.main:app", "--host", "0.0.0.0", "--reload"]

FROM base AS production
RUN uv sync --locked --no-dev --no-editable
USER arena
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "rps_arena.main:app", "--host", "0.0.0.0"]
