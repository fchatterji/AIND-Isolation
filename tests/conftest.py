import pytest

from isolation import Board


class DummyPlayer:
    """Stand-in player for board tests; Board only needs hashable objects."""

    def __init__(self, name):
        self.name = name

    def __repr__(self):
        return f"DummyPlayer({self.name!r})"


@pytest.fixture
def players():
    return DummyPlayer("p1"), DummyPlayer("p2")


@pytest.fixture
def board(players):
    return Board(*players)
