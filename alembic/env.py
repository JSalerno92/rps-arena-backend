from alembic import context
from sqlalchemy import create_engine, pool

from rps_arena.infrastructure.config import Settings
from rps_arena.infrastructure.models import Base

url = Settings().database_url
if not url:
    raise RuntimeError("DATABASE_URL is required for migrations")

if context.is_offline_mode():
    context.configure(url=url, target_metadata=Base.metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()
else:
    engine = create_engine(url, poolclass=pool.NullPool)
    try:
        with engine.connect() as connection:
            context.configure(connection=connection, target_metadata=Base.metadata)
            with context.begin_transaction():
                context.run_migrations()
    finally:
        engine.dispose()
