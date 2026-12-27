"""The getter should never lose a game or save one twice. These run on a real Postgres."""

import os

import httpx2
import pytest

import database
import getter

os.environ.setdefault("POSTGRES_PASSWORD", "only-for-tests")

# My Mac has no Postgres, so skip these there. GitHub always has one, so never skip there.
pytestmark = pytest.mark.skipif(
    "CI" not in os.environ and not database.is_up(), reason="needs a Postgres"
)

PLAYER = "https://api.chess.com/pub/player/mandobug/games"
NOVEMBER = f"{PLAYER}/2026/11"
DECEMBER = f"{PLAYER}/2026/12"


@pytest.fixture
def db():
    """A database with empty tables that disappear after each test."""
    with database.connect() as connection:
        connection.execute("SET search_path TO pg_temp")
        database.create_tables(connection)
        yield connection
        connection.rollback()


class FakeChessCom:
    """Answers like Chess.com and remembers what it was asked."""

    def __init__(self, months, status=200):
        self.months = months
        self.status = status
        self.asked = []
        self.client = httpx2.Client(transport=httpx2.MockTransport(self.answer))

    def answer(self, request):
        address = str(request.url)
        self.asked.append(address)
        if address == getter.MONTHS:
            return httpx2.Response(200, json={"archives": list(self.months)})
        return httpx2.Response(self.status, json={"games": self.months[address]})


def game(number, end_time):
    return {
        "url": f"https://www.chess.com/game/live/{number}",
        "white": {"username": "MandoBug"},
        "black": {"username": "someone"},
        "end_time": end_time,
        "time_control": "600",
        "pgn": "1. e4 e5",
    }


# The last two end in the same second, but they are different games.
FIRST = game(1, 1795000000)
SECOND = game(2, 1798359000)
SAME_SECOND = game(3, 1798359000)


def test_two_games_that_end_in_the_same_second_are_both_saved(db):
    chess_com = FakeChessCom({DECEMBER: [SECOND, SAME_SECOND]})
    assert getter.get_new_games(chess_com.client, db) == 2


def test_running_again_saves_nothing_twice(db):
    chess_com = FakeChessCom({NOVEMBER: [FIRST], DECEMBER: [SECOND]})
    assert getter.get_new_games(chess_com.client, db) == 2
    assert getter.get_new_games(chess_com.client, db) == 0


def test_only_asks_for_months_since_the_last_game(db):
    chess_com = FakeChessCom({NOVEMBER: [FIRST], DECEMBER: [SECOND]})
    getter.get_new_games(chess_com.client, db)

    chess_com.asked.clear()
    getter.get_new_games(chess_com.client, db)
    assert chess_com.asked == [getter.MONTHS, DECEMBER]


def test_stops_if_chess_com_says_no(db):
    chess_com = FakeChessCom({DECEMBER: [SECOND]}, status=403)
    with pytest.raises(httpx2.HTTPStatusError):
        getter.get_new_games(chess_com.client, db)


def test_new_games_wait_for_the_checker(db):
    getter.get_new_games(FakeChessCom({DECEMBER: [SECOND]}).client, db)
    assert db.execute("SELECT status, tries FROM games").fetchall() == [("waiting", 0)]
