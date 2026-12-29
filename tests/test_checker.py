"""The checker should get to every game, even when it crashes in the middle of one."""

import contextlib
import os
import shutil

import chess.engine
import pytest

import checker
import getter

# Black could have won with queen to h4 on the second move, and played a pawn instead.
MISSED_CHECKMATE = "1. f3 e5 2. g4 d6 3. e4 *"


def add_game(db, number, white="someone", black="MandoBug"):
    url = f"https://www.chess.com/game/live/{number}"
    getter.save(
        db,
        {
            "url": url,
            "white": {"username": white},
            "black": {"username": black},
            "end_time": 1798359000 + number,
            "time_control": "600",
            "pgn": MISSED_CHECKMATE,
        },
    )
    return url


def pretend_it_crashed(db, url):
    """Its checker started 11 minutes ago and never finished."""
    db.execute(
        "UPDATE games SET checking_since = now() - interval '11 minutes' WHERE url = %s", [url]
    )


def status(db, url):
    return db.execute("SELECT status FROM games WHERE url = %s", [url]).fetchone()[0]


def test_takes_each_game_once_and_the_newest_first(db):
    older, newer = add_game(db, 1), add_game(db, 2)
    assert checker.take_next_game(db)[0] == newer
    assert checker.take_next_game(db)[0] == older
    assert checker.take_next_game(db) is None


def test_takes_a_game_again_after_a_crash(db):
    url = add_game(db, 1)
    checker.take_next_game(db)
    pretend_it_crashed(db, url)
    assert checker.take_next_game(db)[0] == url


def test_gives_up_after_three_tries_and_moves_on(db):
    strange = add_game(db, 2)
    for _ in range(3):
        assert checker.take_next_game(db)[0] == strange
        pretend_it_crashed(db, strange)

    normal = add_game(db, 1)
    assert checker.take_next_game(db)[0] == normal
    assert status(db, strange) == "failed"


@pytest.fixture(scope="module")
def stockfish():
    # Only skip on my Mac. GitHub has to have it.
    if "CI" not in os.environ and not shutil.which(checker.STOCKFISH):
        pytest.skip("needs Stockfish")
    with chess.engine.SimpleEngine.popen_uci(checker.STOCKFISH) as engine:
        yield engine


def test_finds_a_missed_checkmate_and_saves_it_once(db, stockfish):
    url = add_game(db, 1)
    turns = checker.go_through(stockfish, MISSED_CHECKMATE)
    mine = [turn for turn in turns if not turn.white]
    bugs = checker.rules.find_bugs(mine)
    assert bugs == {4: "missed checkmate"}

    good_moves = {4: checker.find_good_moves(stockfish, turns[3])}
    checker.save(db, url, turns, bugs, good_moves)
    checker.save(db, url, turns, bugs, good_moves)

    assert db.execute("SELECT ply, good_moves FROM bugs").fetchall() == [(4, ["d8h4"])]
    assert db.execute("SELECT count(*) FROM moves").fetchone() == (5,)
    assert status(db, url) == "done"


def test_goes_back_to_games_from_before_the_review(db, stockfish, monkeypatch):
    url = add_game(db, 1)
    turns = checker.go_through(stockfish, MISSED_CHECKMATE)
    checker.save(db, url, turns, {}, {})
    db.execute("UPDATE moves SET next_moves = NULL, score = 1, mate = NULL")

    # The checker opens its own connection each time. Here it has to use the one from the test.
    monkeypatch.setattr(checker.database, "connect", lambda: contextlib.nullcontext(db))
    assert checker.go_back_to_an_old_game(stockfish) is True
    assert checker.go_back_to_an_old_game(stockfish) is False

    lines = db.execute("SELECT next_moves FROM moves ORDER BY ply").fetchall()
    assert lines[2][0][0] == "d8h4"
    assert db.execute("SELECT count(*) FROM bugs").fetchone() == (0,)


def test_looks_at_what_comes_next(stockfish):
    start = chess.STARTING_FEN
    assert 1 <= len(checker.what_comes_next(stockfish, start, "e2e4")) <= 8

    # Queen to h4 is checkmate, so nothing comes after it.
    before_checkmate = "rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2"
    assert checker.what_comes_next(stockfish, before_checkmate, "d8h4") == []
