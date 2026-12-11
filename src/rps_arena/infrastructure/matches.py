from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

from sqlalchemy import or_, select
from sqlalchemy.engine import Engine
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from rps_arena.application.matches import MatchError, MatchInput, opponent_choice
from rps_arena.domain.game import Choice, Mode, Result, Status, resolve, winner
from rps_arena.infrastructure.models import (
    MatchKeyRecord,
    MatchRecord,
    PlayerRecord,
    RoundRecord,
)


def timestamp(value: datetime) -> str:
    return value.astimezone(UTC).isoformat()


def round_data(row: RoundRecord) -> dict[str, Any]:
    return dict(
        id=str(row.id),
        match_id=str(row.match_id),
        round_number=row.round_number,
        player_one_choice=row.player_one_choice,
        player_two_choice=row.player_two_choice,
        result=row.result,
        created_at=timestamp(row.created_at),
    )


def rounds(db: Session, match_id: UUID) -> list[RoundRecord]:
    return list(
        db.scalars(
            select(RoundRecord)
            .where(RoundRecord.match_id == match_id)
            .order_by(RoundRecord.round_number)
        )
    )


def match_data(db: Session, row: MatchRecord) -> dict[str, Any]:
    history = rounds(db, row.id)
    return dict(
        id=str(row.id),
        player_one_id=str(row.player_one_id),
        player_two_id=str(row.player_two_id) if row.player_two_id else None,
        mode=row.mode,
        status=row.status,
        winner=row.winner,
        created_at=timestamp(row.created_at),
        completed_at=timestamp(row.completed_at) if row.completed_at else None,
        player_one_score=sum(r.result == Result.ONE for r in history),
        player_two_score=sum(r.result == Result.TWO for r in history),
    )


def find(db: Session, match_id: UUID, lock: bool = False) -> MatchRecord:
    query = select(MatchRecord).where(MatchRecord.id == match_id)
    if lock:
        query = query.with_for_update()
    row = db.scalar(query)
    if row is None:
        raise MatchError(404, "Match not found")
    return row


class SqlMatchRepository:
    def __init__(self, engine: Engine) -> None:
        self.engine = engine

    def execute(
        self,
        scope: str,
        key: UUID,
        request: dict[str, Any],
        operation: Callable[[Session], dict[str, Any]],
    ) -> dict[str, Any]:
        with Session(self.engine) as db:
            record = MatchKeyRecord(scope=scope, key=key, request=request, response={})
            db.add(record)
            try:
                db.flush()
            except IntegrityError:
                db.rollback()
                existing = db.get(MatchKeyRecord, (scope, key))
                if existing is None:
                    raise
                if existing.request != request:
                    raise MatchError(409, "Idempotency key conflict") from None
                return existing.response
            response = operation(db)
            record.response = response
            db.commit()
            return response

    def create(self, payload: MatchInput, key: UUID) -> dict[str, Any]:
        payload.validate()
        request = dict(
            mode=payload.mode.value,
            player_one_id=str(payload.player_one_id),
            player_two_id=str(payload.player_two_id) if payload.player_two_id else None,
        )

        def operation(db: Session) -> dict[str, Any]:
            for player in (payload.player_one_id, payload.player_two_id):
                if player is not None and db.get(PlayerRecord, player) is None:
                    raise MatchError(404, "Player not found")
            row = MatchRecord(
                id=uuid4(),
                mode=payload.mode.value,
                player_one_id=payload.player_one_id,
                player_two_id=payload.player_two_id,
                status=Status.IN_PROGRESS.value,
                created_at=datetime.now(UTC),
            )
            db.add(row)
            db.flush()
            return match_data(db, row)

        return self.execute("create_match", key, request, operation)

    def play(
        self,
        match_id: UUID,
        key: UUID,
        one: Choice,
        two: Choice | None,
        generate: Callable[[], Choice],
    ) -> dict[str, Any]:
        request = dict(
            player_one_choice=one.value, player_two_choice=two.value if two else None
        )

        def operation(db: Session) -> dict[str, Any]:
            match = find(db, match_id, lock=True)
            if match.status == Status.COMPLETED:
                raise MatchError(409, "Match already completed")
            other = opponent_choice(Mode(match.mode), two, generate)
            history = rounds(db, match_id)
            row = RoundRecord(
                id=uuid4(),
                match_id=match_id,
                round_number=len(history) + 1,
                player_one_choice=one.value,
                player_two_choice=other.value,
                result=resolve(one, other).value,
                created_at=datetime.now(UTC),
            )
            db.add(row)
            history.append(row)
            won = winner(
                sum(r.result == Result.ONE for r in history),
                sum(r.result == Result.TWO for r in history),
            )
            if won is not None:
                match.status = Status.COMPLETED.value
                match.winner = won.value
                match.completed_at = row.created_at
            db.flush()
            return {"round": round_data(row), "match": match_data(db, match)}

        return self.execute(f"round:{match_id}", key, request, operation)

    def get(self, match_id: UUID) -> dict[str, Any]:
        with Session(self.engine) as db:
            return match_data(db, find(db, match_id, lock=True))

    def listing(
        self,
        limit: int,
        offset: int,
        player_id: UUID | None = None,
        mode: Mode | None = None,
        status: Status | None = None,
    ) -> list[dict[str, Any]]:
        with Session(self.engine) as db:
            if self.engine.dialect.name == "postgresql":
                db.connection(execution_options={"isolation_level": "REPEATABLE READ"})
            query = select(MatchRecord)
            if player_id is not None:
                query = query.where(
                    or_(
                        MatchRecord.player_one_id == player_id,
                        MatchRecord.player_two_id == player_id,
                    )
                )
            if mode is not None:
                query = query.where(MatchRecord.mode == mode.value)
            if status is not None:
                query = query.where(MatchRecord.status == status.value)
            rows = db.scalars(
                query.order_by(MatchRecord.created_at.desc(), MatchRecord.id)
                .limit(limit)
                .offset(offset)
            )
            return [match_data(db, row) for row in rows]

    def history(self, match_id: UUID, limit: int, offset: int) -> list[dict[str, Any]]:
        with Session(self.engine) as db:
            find(db, match_id)
            rows = db.scalars(
                select(RoundRecord)
                .where(RoundRecord.match_id == match_id)
                .order_by(RoundRecord.round_number)
                .limit(limit)
                .offset(offset)
            )
            return [round_data(row) for row in rows]
