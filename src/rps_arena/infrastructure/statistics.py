from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

from rps_arena.application.matches import MatchError
from rps_arena.domain.game import Choice, Mode, Result, Status
from rps_arena.infrastructure.models import MatchRecord, PlayerRecord, RoundRecord


def statistics(engine: Engine, player_id: UUID, mode: Mode | None) -> dict[str, object]:
    with Session(engine) as db:
        if engine.dialect.name == "postgresql":
            db.connection(execution_options={"isolation_level": "REPEATABLE READ"})
        if db.get(PlayerRecord, player_id) is None:
            raise MatchError(404, "Player not found")
        query = select(MatchRecord).where(
            or_(
                MatchRecord.player_one_id == player_id,
                MatchRecord.player_two_id == player_id,
            )
        )
        if mode is not None:
            query = query.where(MatchRecord.mode == mode.value)
        matches = list(db.scalars(query))
        positions = {m.id: m.player_one_id == player_id for m in matches}
        completed = [m for m in matches if m.status == Status.COMPLETED]
        won = sum(
            m.winner == (Result.ONE if positions[m.id] else Result.TWO)
            for m in completed
        )
        moves = {c.value: 0 for c in Choice}
        wins = losses = draws = 0
        round_query = select(RoundRecord).where(
            RoundRecord.match_id.in_(query.with_only_columns(MatchRecord.id))
        )
        for row in db.scalars(round_query):
            first = positions.get(row.match_id)
            if first is None:
                continue
            moves[row.player_one_choice if first else row.player_two_choice] += 1
            if row.result == Result.DRAW:
                draws += 1
            elif row.result == (Result.ONE if first else Result.TWO):
                wins += 1
            else:
                losses += 1
        return dict(
            player_id=player_id,
            mode=mode,
            total_matches=len(matches),
            in_progress_matches=len(matches) - len(completed),
            completed_matches=len(completed),
            won_matches=won,
            lost_matches=len(completed) - won,
            win_percentage=round(100 * won / len(completed), 2) if completed else 0.0,
            won_rounds=wins,
            lost_rounds=losses,
            drawn_rounds=draws,
            move_distribution=moves,
        )
