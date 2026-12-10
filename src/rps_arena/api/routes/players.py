from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel, ConfigDict, field_validator
from sqlalchemy.engine import Engine

from rps_arena.api.errors import problem_response
from rps_arena.application.players import (
    IdempotencyConflict,
    PlayerNotFound,
    PlayerRepository,
    new_player,
    update_player,
)
from rps_arena.domain.player import (
    AVATAR_CATALOG,
    Gender,
    validate_avatar,
    validate_name,
)
from rps_arena.infrastructure.players import SqlPlayerRepository


class AvatarOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    emoji: str
    label: str


class PlayerInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str
    gender: Gender
    avatar: str

    _name = field_validator("name")(validate_name)
    _avatar = field_validator("avatar")(validate_avatar)


class PlayerPatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str | None = None
    gender: Gender | None = None
    avatar: str | None = None


class PlayerOutput(PlayerInput):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime
    updated_at: datetime


def create_players_router(engine: Engine | None) -> APIRouter:
    router = APIRouter(prefix="/api/v1", tags=["players"])

    def repository() -> PlayerRepository:
        if engine is None:
            raise HTTPException(503, "Database unavailable")
        return SqlPlayerRepository(engine)

    @router.get("/avatars")
    def avatars() -> list[AvatarOutput]:
        return [AvatarOutput.model_validate(avatar) for avatar in AVATAR_CATALOG]

    @router.post(
        "/players",
        status_code=201,
        responses={code: problem_response(code) for code in (409, 422, 503)},
    )
    def create(
        payload: PlayerInput, key: Annotated[UUID, Header(alias="Idempotency-Key")]
    ) -> PlayerOutput:
        try:
            player = repository().create(
                new_player(payload.name, payload.gender, payload.avatar), key
            )
        except IdempotencyConflict as exc:
            raise HTTPException(
                409, "Idempotency key already used with different content"
            ) from exc
        return PlayerOutput.model_validate(player)

    @router.get(
        "/players", responses={code: problem_response(code) for code in (422, 503)}
    )
    def players(
        limit: Annotated[int, Query(ge=1, le=100)] = 20,
        offset: Annotated[int, Query(ge=0)] = 0,
    ) -> list[PlayerOutput]:
        return [
            PlayerOutput.model_validate(p) for p in repository().list(limit, offset)
        ]

    @router.get(
        "/players/{player_id}",
        responses={code: problem_response(code) for code in (404, 422, 503)},
    )
    def get(player_id: UUID) -> PlayerOutput:
        try:
            return PlayerOutput.model_validate(repository().get(player_id))
        except PlayerNotFound as exc:
            raise HTTPException(404, "Player not found") from exc

    @router.patch(
        "/players/{player_id}",
        responses={code: problem_response(code) for code in (404, 422, 503)},
    )
    def patch(player_id: UUID, payload: PlayerPatch) -> PlayerOutput:
        repo = repository()
        try:
            player = repo.get(player_id)
            merged = PlayerInput.model_validate(
                {"name": player.name, "gender": player.gender, "avatar": player.avatar}
                | payload.model_dump(exclude_unset=True)
            )
            updated = update_player(player, merged.name, merged.gender, merged.avatar)
            return PlayerOutput.model_validate(repo.update(updated))
        except PlayerNotFound as exc:
            raise HTTPException(404, "Player not found") from exc
        except ValueError as exc:
            raise HTTPException(422, "Invalid player update") from exc

    return router
