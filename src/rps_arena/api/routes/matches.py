from collections.abc import Callable
from datetime import datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Header, HTTPException, Query
from pydantic import BaseModel, ConfigDict
from sqlalchemy.engine import Engine

from rps_arena.api.errors import problem_response
from rps_arena.application.matches import MatchError, MatchInput
from rps_arena.domain.game import Choice, Mode, Result, Status
from rps_arena.infrastructure.matches import SqlMatchRepository
from rps_arena.infrastructure.statistics import statistics


class StatisticsOutput(BaseModel):
    player_id: UUID
    mode: Mode | None
    total_matches: int
    in_progress_matches: int
    completed_matches: int
    won_matches: int
    lost_matches: int
    win_percentage: float
    won_rounds: int
    lost_rounds: int
    drawn_rounds: int
    move_distribution: dict[str, int]


class CreateMatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    mode: Mode
    player_one_id: UUID
    player_two_id: UUID | None = None


class PlayRound(BaseModel):
    model_config = ConfigDict(extra="forbid")
    player_one_choice: Choice
    player_two_choice: Choice | None = None


class MatchOutput(CreateMatch):
    id: UUID
    status: Status
    winner: Result | None
    created_at: datetime
    completed_at: datetime | None
    player_one_score: int
    player_two_score: int


class RoundOutput(BaseModel):
    id: UUID
    match_id: UUID
    round_number: int
    player_one_choice: Choice
    player_two_choice: Choice
    result: Result
    created_at: datetime


class PlayOutput(BaseModel):
    round: RoundOutput
    match: MatchOutput


Key = Annotated[UUID, Header(alias="Idempotency-Key")]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]


def create_matches_router(
    engine: Engine | None, generate: Callable[[], Choice]
) -> APIRouter:
    router = APIRouter(
        prefix="/api/v1",
        tags=["matches"],
        responses={code: problem_response(code) for code in (404, 409, 422, 503)},
    )

    def repo() -> SqlMatchRepository:
        if engine is None:
            raise HTTPException(503, "Database unavailable")
        return SqlMatchRepository(engine)

    @router.post("/matches", status_code=201)
    def create(payload: CreateMatch, key: Key) -> MatchOutput:
        try:
            data = repo().create(
                MatchInput(payload.mode, payload.player_one_id, payload.player_two_id),
                key,
            )
            return MatchOutput.model_validate(data)
        except MatchError as exc:
            raise HTTPException(exc.status, str(exc)) from exc

    @router.get("/matches")
    def listing(
        limit: Limit = 20,
        offset: Offset = 0,
        player_id: UUID | None = None,
        mode: Mode | None = None,
        status: Status | None = None,
    ) -> list[MatchOutput]:
        return [
            MatchOutput.model_validate(row)
            for row in repo().listing(limit, offset, player_id, mode, status)
        ]

    @router.get("/matches/{match_id}")
    def get(match_id: UUID) -> MatchOutput:
        try:
            return MatchOutput.model_validate(repo().get(match_id))
        except MatchError as exc:
            raise HTTPException(exc.status, str(exc)) from exc

    @router.post("/matches/{match_id}/rounds", status_code=201)
    def play(match_id: UUID, payload: PlayRound, key: Key) -> PlayOutput:
        try:
            if (
                "player_two_choice" in payload.model_fields_set
                and payload.player_two_choice is None
            ):
                raise MatchError(422, "Omit the second choice or supply a valid move")
            return PlayOutput.model_validate(
                repo().play(
                    match_id,
                    key,
                    payload.player_one_choice,
                    payload.player_two_choice,
                    generate,
                )
            )
        except MatchError as exc:
            raise HTTPException(exc.status, str(exc)) from exc

    @router.get("/matches/{match_id}/rounds")
    def history(
        match_id: UUID, limit: Limit = 20, offset: Offset = 0
    ) -> list[RoundOutput]:
        try:
            return [
                RoundOutput.model_validate(row)
                for row in repo().history(match_id, limit, offset)
            ]
        except MatchError as exc:
            raise HTTPException(exc.status, str(exc)) from exc

    @router.get("/players/{player_id}/statistics")
    def player_statistics(
        player_id: UUID, mode: Mode | None = None
    ) -> StatisticsOutput:
        try:
            return StatisticsOutput.model_validate(
                statistics(repo().engine, player_id, mode)
            )
        except MatchError as exc:
            raise HTTPException(exc.status, str(exc)) from exc

    return router
