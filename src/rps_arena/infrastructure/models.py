from datetime import datetime
from uuid import UUID

from sqlalchemy import JSON, DateTime, String, Uuid
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class PlayerRecord(Base):
    __tablename__ = "players"

    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    gender: Mapped[str] = mapped_column(String(16))
    avatar: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class PlayerCreationRecord(Base):
    __tablename__ = "player_creation_keys"

    key: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    request: Mapped[dict[str, str]] = mapped_column(JSON)
    response: Mapped[dict[str, str]] = mapped_column(JSON)
