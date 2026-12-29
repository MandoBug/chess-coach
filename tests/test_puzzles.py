"""Only good puzzles near my level, and never the same one twice."""

import io
from compression import zstd

import pytest

import puzzles

COLUMNS = (
    "PuzzleId,FEN,Moves,Rating,RatingDeviation,Popularity,NbPlays,"
    "Themes,GameUrl,OpeningTags,DailyDate"
)
POSITION = "r6k/pp2r2p/4Rp1Q/3p4/8/1N1P2R1/PqP2bPP/7K b - - 0 24"


def row(id, rating, popularity=95, plays=5000):
    return (
        f"{id},{POSITION},f2g3 e6e7 b2b1,{rating},76,{popularity},{plays},"
        f"crushing hangingPiece,https://lichess.org/787zsVup/black#48,,"
    )


def lichess_file(*rows):
    """The same kind of file Lichess has, just very small."""
    return io.BytesIO(zstd.compress("\n".join([COLUMNS, *rows, ""]).encode()))


def fill(db, *rows):
    return puzzles.fill(db, puzzles.room_left(db), lichess_file(*rows))


def ids(db):
    return [id for (id,) in db.execute("SELECT id FROM puzzles ORDER BY id")]


def test_saves_what_a_puzzle_needs(db):
    assert fill(db, row("abc12", 870)) == 1
    assert db.execute("SELECT * FROM puzzles").fetchone() == (
        "abc12",
        POSITION,
        ["f2g3", "e6e7", "b2b1"],
        870,
        ["crushing", "hangingPiece"],
    )


def test_skips_puzzles_that_are_too_hard_or_not_liked(db):
    fill(
        db,
        row("good1", 800),
        row("hard1", 2400),
        row("bad01", 800, popularity=20),
        row("new01", 800, plays=3),
    )
    assert ids(db) == ["good1"]


def test_stops_when_a_level_is_full(db, monkeypatch):
    monkeypatch.setattr(puzzles, "PER_LEVEL", 2)
    assert fill(db, *(row(f"easy{n}", 500 + n) for n in range(5)), row("next1", 600)) == 3
    assert ids(db) == ["easy0", "easy1", "next1"]


def test_running_it_again_only_fills_what_is_missing(db, monkeypatch):
    monkeypatch.setattr(puzzles, "PER_LEVEL", 3)
    rows = [row(f"easy{n}", 500) for n in range(5)]
    fill(db, *rows[:2])
    assert fill(db, *rows) == 1
    assert puzzles.room_left(db)[500] == 0


def test_stops_loudly_if_lichess_changes_the_file(db):
    file = io.BytesIO(zstd.compress(b"something,else\n1,2\n"))
    with pytest.raises(KeyError):
        puzzles.fill(db, puzzles.room_left(db), file)
