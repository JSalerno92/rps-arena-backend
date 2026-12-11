from datetime import datetime
from typing import Any
from uuid import UUID

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    UniqueConstraint,
    Uuid,
)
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


class MatchRecord(Base):
    __tablename__ = "matches"
    __table_args__ = (
        Index("ix_matches_player_one", "player_one_id", "created_at"),
        Index("ix_matches_player_two", "player_two_id", "created_at"),
        Index("ix_matches_mode_status", "mode", "status", "created_at"),
        CheckConstraint("mode in ('pve','pvp')"),
        CheckConstraint(
            "(mode = 'pve' and player_two_id is null) or "
            "(mode = 'pvp' and player_two_id is not null "
            "and player_one_id <> player_two_id)"
        ),
        CheckConstraint(
            "(status = 'in_progress' and winner is null "
            "and completed_at is null) or "
            "(status = 'completed' and winner is not null "
            "and winner in ('player_one','player_two') "
            "and completed_at is not null)"
        ),
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    player_one_id: Mapped[UUID] = mapped_column(ForeignKey("players.id"))
    player_two_id: Mapped[UUID | None] = mapped_column(ForeignKey("players.id"))
    mode: Mapped[str] = mapped_column(String(16))
    status: Mapped[str] = mapped_column(String(16))
    winner: Mapped[str | None] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class RoundRecord(Base):
    __tablename__ = "rounds"
    __table_args__ = (
        UniqueConstraint("match_id", "round_number"),
        CheckConstraint("round_number > 0"),
        CheckConstraint("player_one_choice in ('rock','paper','scissors')"),
        CheckConstraint("player_two_choice in ('rock','paper','scissors')"),
        CheckConstraint("result in ('player_one','player_two','draw')"),
    )
    id: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    match_id: Mapped[UUID] = mapped_column(ForeignKey("matches.id"))
    round_number: Mapped[int] = mapped_column()
    player_one_choice: Mapped[str] = mapped_column(String(16))
    player_two_choice: Mapped[str] = mapped_column(String(16))
    result: Mapped[str] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))


class MatchKeyRecord(Base):
    __tablename__ = "match_keys"
    scope: Mapped[str] = mapped_column(String(64), primary_key=True)
    key: Mapped[UUID] = mapped_column(Uuid, primary_key=True)
    request: Mapped[dict[str, Any]] = mapped_column(JSON)
    response: Mapped[dict[str, Any]] = mapped_column(JSON)
