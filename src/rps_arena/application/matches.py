from collections.abc import Callable
from dataclasses import dataclass
from secrets import choice
from uuid import UUID

from rps_arena.domain.game import Choice, Mode


class MatchError(Exception):
    def __init__(self, status: int, detail: str) -> None:
        self.status = status
        super().__init__(detail)


@dataclass(frozen=True)
class MatchInput:
    mode: Mode
    player_one_id: UUID
    player_two_id: UUID | None

    def validate(self) -> None:
        if self.mode == Mode.PVE and self.player_two_id is not None:
            raise MatchError(422, "PvE cannot have a second player")
        if self.mode == Mode.PVP and (
            self.player_two_id is None or self.player_two_id == self.player_one_id
        ):
            raise MatchError(422, "PvP requires two distinct players")


def computer_choice() -> Choice:
    return choice(tuple(Choice))


def opponent_choice(
    mode: Mode, supplied: Choice | None, generate: Callable[[], Choice]
) -> Choice:
    if mode == Mode.PVE:
        if supplied is not None:
            raise MatchError(422, "Computer choice must not be supplied")
        return generate()
    if supplied is None:
        raise MatchError(422, "Second player choice is required")
    return supplied
