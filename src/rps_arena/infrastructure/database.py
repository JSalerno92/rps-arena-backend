from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import SQLAlchemyError


def build_engine(database_url: str) -> Engine | None:
    if not database_url:
        return None

    return create_engine(database_url, pool_pre_ping=True)


def database_is_ready(engine: Engine | None) -> bool:
    if engine is None:
        return False

    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return False

    return True
