"""Going back over a game: which moves are worth a look, and what it says about them."""

import httpx2
import pytest
from fastapi.testclient import TestClient
from psycopg.types.json import Jsonb

import api
import review

# White hangs a knight on move 3, and I take it. On move 4 I give my queen away.
GAME = "1. e4 e5 2. Nf3 d6 3. Nxe5 dxe5 4. d3 Qg5 5. Bxg5 *"
MOVES = ["e4", "e5", "Nf3", "d6", "Nxe5", "dxe5", "d3", "Qg5", "Bxg5"]
# From white's side, so below 0 is good for me.
SCORES = [30, 30, 40, 40, -300, -310, -320, 500, 500]
# What Stockfish would say comes next, after each of those moves.
NEXT = [
    ["e7e5"],
    ["g1f3"],
    ["d7d6"],
    ["d2d4"],
    ["d6e5", "d2d3"],
    ["d2d3"],
    ["g8f6", "b1c3"],
    ["c1g5"],
    ["f7f6"],
]


@pytest.fixture
def page(db):
    api.app.dependency_overrides[api.open_database] = lambda: db
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def add_game(db, number=1, me="black", scores=SCORES, next_moves=NEXT, status="done"):
    url = f"https://www.chess.com/game/live/{number}"
    them = "white" if me == "black" else "black"
    names = {me: "MandoBug", them: "someone"}
    results = {me: {"result": "timeout"}, them: {"result": "win"}}
    db.execute(
        """
        INSERT INTO games (url, white, black, end_time, time_control, pgn, raw, status)
        VALUES (%s, %s, %s, to_timestamp(%s), '600', %s, %s, %s)
        """,
        [url, names["white"], names["black"], 1798359000 + number, GAME, Jsonb(results), status],
    )
    for ply, (move, score, line) in enumerate(zip(MOVES, scores, next_moves, strict=True), start=1):
        db.execute(
            "INSERT INTO moves (game_url, ply, move, score, next_moves) VALUES (%s, %s, %s, %s, %s)",
            [url, ply, move, score, line],
        )
    return url


def add_bug(db, url, ply):
    return db.execute(
        """
        INSERT INTO bugs (game_url, ply, kind, position, good_moves, chance_lost)
        VALUES (%s, %s, 'worst move', '', '{g8f6}', 60) RETURNING id
        """,
        [url, ply],
    ).fetchone()[0]


def moments(page, number=1):
    return page.get(f"/games/{number}").json()["moments"]


def test_a_catch_and_a_mistake(page, db):
    add_game(db)
    caught, mistake = moments(page)

    assert (caught["kind"], caught["ply"], caught["move"]) == ("caught", 6, "d6e5")
    assert caught["reason"].startswith("Takes back") or "for free" in caught["reason"]

    assert (mistake["kind"], mistake["their_move"], mistake["move"]) == ("mistake", "d2d3", "d8g5")
    assert mistake["reason"].startswith("It put your queen on g5 in danger.")
    assert mistake["arrows"] == ["c1g5"]
    assert mistake["better"]["move"] == "g8f6"


def test_the_story_of_the_whole_game(page, db):
    add_game(db)
    game = page.get("/games/1").json()
    assert (game["result"], game["how"]) == ("lost", "your time ran out")
    assert (game["my_moves"], game["mistakes"]) == (4, 1)
    # Even at the start, winning after their mistake, and lost after mine.
    chances = game["chances"]
    assert len(chances) == len(MOVES) + 1
    assert chances[0] == 50
    assert chances[7] > 70
    assert chances[8] < 30


def test_the_same_game_from_the_other_side(page, db):
    # Now I'm the one who gives a knight away, and then I get a queen for it.
    add_game(db, me="white")
    assert [(moment["kind"], moment["ply"]) for moment in moments(page)] == [
        ("mistake", 5),
        ("caught", 9),
    ]


def test_their_mistake_followed_by_mine_is_a_missed_chance(page, db):
    # Taking the knight does not help here, so the chance is gone.
    add_game(db, scores=[30, 30, 40, 40, -300, 40, 40, 40, 40])
    assert [moment["kind"] for moment in moments(page)] == ["missed chance"]


def test_an_open_bug_keeps_its_answer(page, db):
    url = add_game(db)
    # Another bug first, so the bug and my try at it don't both end up with number 1.
    add_bug(db, url, ply=6)
    bug = add_bug(db, url, ply=8)
    mistake = moments(page)[-1]
    assert mistake["bug"] == {"id": bug, "solved": False}
    assert mistake["better"] is None
    assert "g8f6" not in page.get("/games/1").text

    db.execute("INSERT INTO solves (bug_id, move, good) VALUES (%s, 'g8f6', true)", [bug])
    mistake = moments(page)[-1]
    assert mistake["bug"]["solved"] is True
    assert mistake["better"]["move"] == "g8f6"


def test_an_old_game_is_not_ready_until_stockfish_went_back(page, db):
    add_game(db, next_moves=[None] * len(MOVES))
    assert page.get("/games").json()["games"][0]["status"] == "checking"
    assert page.get("/games/1").status_code == 404


def test_lists_my_games_newest_first(page, db):
    add_game(db, 1)
    add_game(db, 2, status="waiting")
    games = page.get("/games").json()["games"]
    assert [(game["id"], game["status"], game["mistakes"]) for game in games] == [
        ("2", "waiting", 0),
        ("1", "done", 1),
    ]


def test_checkmate_belongs_to_whoever_just_moved():
    # Stockfish says "checkmate in 0" for both sides, so the last mover has to tell them apart.
    assert review.for_white(None, 0, white_moved=True) > review.for_white(500, None, True)
    assert review.for_white(None, 0, white_moved=False) < review.for_white(-500, None, True)


def answer_with(monkeypatch, status):
    chess_com = httpx2.Client(
        transport=httpx2.MockTransport(lambda _: httpx2.Response(status, json={"archives": []}))
    )
    monkeypatch.setitem(api.app.dependency_overrides, api.open_chess_com, lambda: chess_com)


def test_asks_chess_com_right_now(page, monkeypatch):
    answer_with(monkeypatch, 200)
    assert page.post("/games/check").json() == {"new": 0}
    answer_with(monkeypatch, 503)
    assert page.post("/games/check").status_code == 502
