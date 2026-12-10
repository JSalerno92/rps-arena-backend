from dataclasses import replace
from datetime import UTC, datetime
from typing import Protocol
from uuid import UUID, uuid4

from rps_arena.domain.player import Gender, Player, validate_avatar, validate_name


class PlayerRepository(Protocol):
    def create(self, player: Player, key: UUID) -> Player: ...
    def get(self, player_id: UUID) -> Player: ...
    def list(self, limit: int, offset: int) -> list[Player]: ...
    def update(self, player: Player) -> Player: ...


class PlayerNotFound(Exception):
    pass


class IdempotencyConflict(Exception):
    pass


def new_player(name: str, gender: Gender, avatar: str) -> Player:
    now = datetime.now(UTC)
    return Player(
        uuid4(), validate_name(name), gender, validate_avatar(avatar), now, now
    )


def update_player(player: Player, name: str, gender: Gender, avatar: str) -> Player:
    return replace(
        player,
        name=validate_name(name),
        gender=gender,
        avatar=validate_avatar(avatar),
        updated_at=datetime.now(UTC),
    )
