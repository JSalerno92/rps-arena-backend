import pytest

from rps_arena.domain.game import Choice, Result, resolve, winner


@pytest.mark.parametrize(
    "one,two,expected",
    [
        ("rock", "rock", "draw"),
        ("rock", "paper", "player_two"),
        ("rock", "scissors", "player_one"),
        ("paper", "rock", "player_one"),
        ("paper", "paper", "draw"),
        ("paper", "scissors", "player_two"),
        ("scissors", "rock", "player_two"),
        ("scissors", "paper", "player_one"),
        ("scissors", "scissors", "draw"),
    ],
)
def test_resolution(one: str, two: str, expected: str) -> None:
    assert resolve(Choice(one), Choice(two)) == Result(expected)


def test_best_of_three() -> None:
    assert winner(0, 0) is None
    assert winner(1, 1) is None
    assert winner(2, 0) == Result.ONE
    assert winner(2, 1) == Result.ONE
    assert winner(1, 2) == Result.TWO
