from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from rps_arena.application.players import IdempotencyConflict, PlayerNotFound
from rps_arena.domain.player import Gender, Player
from rps_arena.infrastructure.models import PlayerCreationRecord, PlayerRecord


def to_player(record: PlayerRecord) -> Player:
    return Player(
        record.id,
        record.name,
        Gender(record.gender),
        record.avatar,
        record.created_at.astimezone(UTC),
        record.updated_at.astimezone(UTC),
    )


def snapshot(player: Player) -> dict[str, str]:
    return {
        "id": str(player.id),
        "name": player.name,
        "gender": player.gender.value,
        "avatar": player.avatar,
        "created_at": player.created_at.isoformat(),
        "updated_at": player.updated_at.isoformat(),
    }


def restore(data: dict[str, str]) -> Player:
    return Player(
        UUID(data["id"]),
        data["name"],
        Gender(data["gender"]),
        data["avatar"],
        datetime.fromisoformat(data["created_at"]),
        datetime.fromisoformat(data["updated_at"]),
    )


class SqlPlayerRepository:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def create(self, player: Player, key: UUID) -> Player:
        request = {
            "name": player.name,
            "gender": player.gender.value,
            "avatar": player.avatar,
        }
        with Session(self.engine) as db:
            db.add(
                PlayerCreationRecord(
                    key=key, request=request, response=snapshot(player)
                )
            )
            try:
                db.flush()
                db.add(
                    PlayerRecord(
                        id=player.id,
                        name=player.name,
                        gender=player.gender.value,
                        avatar=player.avatar,
                        created_at=player.created_at,
                        updated_at=player.updated_at,
                    )
                )
                db.commit()
            except IntegrityError:
                db.rollback()
                existing = db.get(PlayerCreationRecord, key)
                if existing is None:
                    raise
                if existing.request != request:
                    raise IdempotencyConflict from None
                return restore(existing.response)
        return player

    def get(self, player_id: UUID) -> Player:
        with Session(self.engine) as db:
            record = db.get(PlayerRecord, player_id)
            if record is None:
                raise PlayerNotFound
            return to_player(record)

    def list(self, limit: int, offset: int) -> list[Player]:
        with Session(self.engine) as db:
            query = (
                select(PlayerRecord)
                .order_by(PlayerRecord.created_at, PlayerRecord.id)
                .offset(offset)
                .limit(limit)
            )
            return [to_player(record) for record in db.scalars(query)]

    def update(self, player: Player) -> Player:
        with Session(self.engine) as db:
            record = db.get(PlayerRecord, player.id)
            if record is None:
                raise PlayerNotFound
            record.name = player.name
            record.gender = player.gender.value
            record.avatar = player.avatar
            record.updated_at = player.updated_at
            db.commit()
        return player
