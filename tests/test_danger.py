"""Which pieces are in danger. These are small boards I can check by eye."""

import chess
import pytest
from fastapi.testclient import TestClient
from psycopg.types.json import Jsonb

import api
import danger

# Their knight on e5 can be taken by my rook. My bishop on c3 is protected by a pawn.
BOARD = "4k3/8/8/4n3/8/2B5/1P6/4R1K1 w - - 0 1"


def loose(position):
    return [chess.square_name(square) for square in danger.find_loose_pieces(chess.Board(position))]


def test_attacked_and_not_protected():
    assert loose(BOARD) == ["e5"]


def test_one_protector_is_enough():
    assert loose("4k3/8/3p4/4n3/8/8/8/4R1K1 w - - 0 1") == []


def test_both_sides_count():
    # The rooks look at each other, and nobody helps.
    assert loose("4r3/8/2k5/8/8/6K1/8/4R3 w - - 0 1") == ["e1", "e8"]


def test_pawns_and_kings_do_not_count():
    # My rook attacks a pawn that nothing protects, and gives check.
    assert loose("4k3/8/8/8/8/8/p3R3/6K1 b - - 0 1") == []


def test_something_in_the_way():
    assert loose("4k3/8/8/4n3/4P3/8/8/4R1K1 w - - 0 1") == []


def test_leaves_out_boards_where_a_pin_makes_it_confusing():
    # The knight on e4 looks protected by the pawn on d3, but that pawn is pinned to the king.
    board = chess.Board("4k3/8/8/1b6/4N2r/3P4/8/5K2 w - - 0 1")
    assert not danger.is_good_practice(board)
    assert danger.is_good_practice(chess.Board(BOARD))


@pytest.fixture
def page(db):
    api.app.dependency_overrides[api.open_database] = lambda: db
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def tap(page, square, position=BOARD):
    return page.post("/danger/taps", json={"position": position, "me": "white", "square": square})


def test_says_why(page, db):
    found = tap(page, "e5").json()
    assert found["good"] is True
    assert found["reason"] == (
        "Your rook and bishop attack their knight on e5, and nothing protects it."
    )
    assert found["arrows"] == ["e1e5", "c3e5"]

    safe = tap(page, "c3").json()
    assert (safe["good"], safe["reason"]) == (False, "Nothing attacks your bishop on c3.")
    assert db.execute("SELECT square, good FROM danger_taps ORDER BY id").fetchall() == [
        ("e5", True),
        ("c3", False),
    ]


def test_says_who_protects_a_piece(page):
    answer = tap(page, "e5", "4k3/8/3p4/4n3/8/8/8/4R1K1 w - - 0 1").json()
    assert answer["reason"] == "Their pawn protects their knight on e5."
    assert answer["arrows"] == ["d6e5"]


def test_a_pawn_is_not_a_wrong_tap(page, db):
    assert tap(page, "b2").json()["counts"] is False
    assert tap(page, "h5").status_code == 404
    assert tap(page, "e5", "nonsense").status_code == 422
    assert db.execute("SELECT count(*) FROM danger_taps").fetchone() == (0,)


def test_finds_boards_in_my_games_and_never_the_same_one_twice(page, db):
    # After 3. Nxe5, that knight is attacked by the pawn on d6 and nothing protects it.
    db.execute(
        """
        INSERT INTO games (url, white, black, end_time, time_control, pgn, raw, status)
        VALUES ('a/1', 'MandoBug', 'someone', now(), '600', %s, %s, 'done')
        """,
        ["1. e4 e5 2. Nf3 d6 3. Nxe5 *", Jsonb({})],
    )
    answer = page.get("/danger/next")
    board = answer.json()["board"]
    assert (board["last_move"], board["me"], board["to_find"]) == ("f3e5", "white", 1)
    assert "square" not in board

    assert tap(page, "e5", board["position"]).json()["good"] is True
    assert page.get("/danger/next").json()["board"] is None


def test_uses_puzzles_when_my_games_run_out(page, db):
    db.execute(
        "INSERT INTO puzzles VALUES ('abc12', %s, '{e8d8,e1e5}', 600, '{hangingPiece}')",
        ["4k3/8/8/4n3/8/2B5/1P6/4R1K1 b - - 0 1"],
    )
    board = page.get("/danger/next").json()["board"]
    assert (board["last_move"], board["me"], board["to_find"]) == ("e8d8", "white", 1)


def test_shows_all_of_them(page):
    answer = page.post("/danger/show-me", json={"position": BOARD, "me": "white"})
    assert [piece["square"] for piece in answer.json()["pieces"]] == ["e5"]
