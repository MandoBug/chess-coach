"""Picking puzzles near my level, checking my moves, and bringing back the ones I missed."""

import pytest
from fastapi.testclient import TestClient

import api
import practice

# They play f2g3. Then I find e6e7, they play b2b1, and so on, for three moves.
POSITION = "r6k/pp2r2p/4Rp1Q/3p4/8/1N1P2R1/PqP2bPP/7K b - - 0 24"
MOVES = ["f2g3", "e6e7", "b2b1", "b3c1", "b1c1", "h6c1"]

# White has two different checkmates here after h7h6: queen takes g7 and rook to e8.
TWO_MATES = "6k1/5ppp/5PQ1/8/8/8/8/4R1K1 b - - 0 1"


@pytest.fixture
def page(db):
    api.app.dependency_overrides[api.open_database] = lambda: db
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def add_puzzle(db, id, rating=600, position=POSITION, moves=MOVES):
    db.execute(
        "INSERT INTO puzzles VALUES (%s, %s, %s, %s, %s)",
        [id, position, moves, rating, ["fork", "long"]],
    )


def play(page, id, *moves):
    return page.post(f"/puzzles/{id}/moves", json={"moves": moves})


def solve(page, id):
    return [play(page, id, *MOVES[1 : 2 * n + 2 : 2]).json() for n in range(3)][-1]


def next_id(page):
    puzzle = page.get("/puzzles/next").json()["puzzle"]
    return puzzle and puzzle["id"]


def days_pass(db, days):
    db.execute("UPDATE puzzle_tries SET tried_at = tried_at - %s * interval '1 day'", [days])


def tries(db):
    return [good for (good,) in db.execute("SELECT good FROM puzzle_tries ORDER BY id")]


def test_never_sends_the_answer_early(page, db):
    add_puzzle(db, "abc12")
    puzzle = page.get("/puzzles/next").json()["puzzle"]
    assert (puzzle["their_move"], puzzle["moves_to_find"]) == ("f2g3", 3)
    assert "e6e7" not in str(puzzle)

    wrong = play(page, "abc12", "h6f6").json()
    assert (wrong["good"], wrong["reply"], wrong["themes"]) == (False, None, None)
    assert wrong["why"] is None
    assert "e6e7" not in str(wrong)


def test_plays_their_reply_until_i_found_every_move(page, db):
    add_puzzle(db, "abc12")
    first = play(page, "abc12", "e6e7").json()
    assert (first["good"], first["done"], first["reply"]) == (True, False, "b2b1")
    assert tries(db) == []

    last = solve(page, "abc12")
    assert (last["done"], last["first_try"], last["themes"]) == (True, True, ["fork", "long"])
    assert tries(db) == [True]


def test_says_why_each_move_works_once_im_done(page, db):
    add_puzzle(db, "abc12")
    first, second, third = [why["reason"] for why in solve(page, "abc12")["why"]]
    assert first.startswith("Gets your rook out of danger, takes their rook for free")
    assert second == "Threatens checkmate."
    assert third.endswith("takes back their queen. In the end you win a queen for a knight.")

    play(page, "abc12", "h6f6")
    assert page.post("/puzzles/abc12/show-me").json()["why"][0]["reason"] == first


def test_says_what_a_wrong_move_does_to_me(page, db):
    add_puzzle(db, "abc12")
    assert play(page, "abc12", "h6h7").json()["problem"] == "That puts your queen in danger."


def test_any_checkmate_is_good_enough(page, db):
    add_puzzle(db, "mate1", position=TWO_MATES, moves=["h7h6", "g6g7"])
    other = play(page, "mate1", "e1e8").json()
    assert (other["good"], other["done"]) == (True, True)
    # It explains the move I played, not the one in the answer.
    assert "Your rook covers" in other["why"][0]["reason"]


def test_moves_that_make_no_sense_are_not_tries(page, db):
    add_puzzle(db, "abc12")
    assert play(page, "abc12", "a1a8").status_code == 404
    assert play(page, "abc12", "h6f6", "e6e7").status_code == 404
    assert play(page, "abc12", "e6e7", "b3c1", "h6c1", "c1c2").status_code == 404
    assert play(page, "nope1", "e6e7").status_code == 404
    assert tries(db) == []


def test_a_missed_puzzle_comes_back_after_3_days_until_i_get_it(page, db):
    add_puzzle(db, "abc12")
    play(page, "abc12", "h6f6")
    assert solve(page, "abc12")["first_try"] is False
    days_pass(db, 2)
    assert next_id(page) is None

    days_pass(db, 1)
    back = page.get("/puzzles/next").json()["puzzle"]
    assert (back["id"], back["seen_before"]) == ("abc12", True)

    assert solve(page, "abc12")["first_try"] is True
    days_pass(db, 30)
    assert next_id(page) is None


def test_gives_me_new_ones_near_my_level(page, db):
    add_puzzle(db, "hard1", rating=1500)
    add_puzzle(db, "near1", rating=620)
    add_puzzle(db, "easy1", rating=400)
    assert next_id(page) == "near1"


def test_skips_what_the_board_cant_do(page, db):
    add_puzzle(db, "abc12")
    db.execute("UPDATE puzzles SET themes = '{fork,underPromotion}'")
    assert next_id(page) is None


def test_my_level_follows_how_i_do(page, db):
    assert practice.my_level(db) == practice.START_LEVEL
    add_puzzle(db, "good1", rating=600)
    assert solve(page, "good1")["level"] == 620

    add_puzzle(db, "miss1", rating=620)
    assert play(page, "miss1", "h6f6").json()["level"] == 600

    # Only the first time counts, so I can't get it back by doing the same one again.
    assert solve(page, "miss1")["level"] == 600


def test_shows_the_answer_only_after_a_try(page, db):
    add_puzzle(db, "abc12")
    assert page.post("/puzzles/abc12/show-me").status_code == 409
    play(page, "abc12", "h6f6")
    assert page.post("/puzzles/abc12/show-me").json()["moves"] == MOVES


def test_the_warm_up_is_easy_and_never_moves_my_level(page, db):
    def next_in_warm_up():
        puzzle = page.get("/puzzles/next", params={"lesson": "warm-up"}).json()["puzzle"]
        return puzzle and puzzle["id"]

    add_puzzle(db, "near1", rating=600)
    add_puzzle(db, "easy1", rating=400)
    assert next_in_warm_up() == "easy1"

    miss = page.post("/puzzles/easy1/moves", json={"moves": ["h6f6"], "lesson": "warm-up"}).json()
    assert (miss["good"], miss["level"]) == (False, practice.START_LEVEL)
    assert next_in_warm_up() == "near1"

    # It's not lost. I get it again with the normal puzzles.
    days_pass(db, 3)
    assert next_id(page) == "easy1"
