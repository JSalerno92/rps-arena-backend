from collections.abc import AsyncIterator, Callable
from contextlib import asynccontextmanager

from fastapi import FastAPI

from rps_arena.api.errors import install_error_handlers
from rps_arena.api.routes.health import create_health_router
from rps_arena.api.routes.players import create_players_router
from rps_arena.infrastructure.config import Settings
from rps_arena.infrastructure.database import build_engine, database_is_ready


def create_app(
    settings: Settings | None = None,
    *,
    check_database: Callable[[], bool] | None = None,
) -> FastAPI:
    settings = settings or Settings()
    engine = build_engine(settings.database_url) if check_database is None else None

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            if engine is not None:
                engine.dispose()

    app = FastAPI(
        title="Rock Paper Scissors Arena",
        description="A REST API for Rock Paper Scissors matches.",
        version="0.2.0",
        lifespan=lifespan,
    )

    def default_check() -> bool:
        return database_is_ready(engine)

    install_error_handlers(app)
    app.include_router(create_health_router(check_database or default_check))
    app.include_router(create_players_router(engine))
    return app


app = create_app()
