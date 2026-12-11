from enum import StrEnum


class Choice(StrEnum):
    ROCK = "rock"
    PAPER = "paper"
    SCISSORS = "scissors"


class Result(StrEnum):
    ONE = "player_one"
    TWO = "player_two"
    DRAW = "draw"


class Mode(StrEnum):
    PVE = "pve"
    PVP = "pvp"


class Status(StrEnum):
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"


def resolve(one: Choice, two: Choice) -> Result:
    if one == two:
        return Result.DRAW
    beats = {
        Choice.ROCK: Choice.SCISSORS,
        Choice.PAPER: Choice.ROCK,
        Choice.SCISSORS: Choice.PAPER,
    }
    return Result.ONE if beats[one] == two else Result.TWO


def winner(one: int, two: int) -> Result | None:
    if one >= 2:
        return Result.ONE
    if two >= 2:
        return Result.TWO
    return None
