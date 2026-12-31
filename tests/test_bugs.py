"""Getting a bug to fix, and trying to fix it."""

import pytest
from fastapi.testclient import TestClient

import api
import checker

# Black has checkmate with queen to h4 here, and played a pawn to d6 instead.
PGN = "1. f3 e5 2. g4 d6 3. e4 *"
POSITION = "rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2"


@pytest.fixture
def page(db):
    """The web page, talking to an API that uses the test database."""
    api.app.dependency_overrides[api.open_database] = lambda: db
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def add_bug(db, number, chance_lost, good_moves=("d8h4", "d7d5")):
    url = f"https://www.chess.com/game/live/{number}"
    db.execute(
        """
        INSERT INTO games (url, white, black, end_time, time_control, pgn, raw, status)
        VALUES (%s, 'someone', 'MandoBug', now(), '600', %s, '{}', 'done')
        """,
        [url, PGN],
    )
    db.execute("INSERT INTO moves (game_url, ply, move) VALUES (%s, 4, 'd6')", [url])
    return db.execute(
        """
        INSERT INTO bugs (game_url, ply, kind, position, good_moves, chance_lost)
        VALUES (%s, 4, 'missed checkmate', %s, %s, %s) RETURNING id
        """,
        [url, POSITION, list(good_moves), chance_lost],
    ).fetchone()[0]


def try_move(page, bug, move):
    return page.post(f"/bugs/{bug}/solves", json={"move": move})


def next_bug(page):
    return page.get("/bugs/next").json()["bug"]


def a_day_passes(db, days=1):
    db.execute("UPDATE solves SET tried_at = tried_at - %s * interval '1 day'", [days])


def fix(page, db, bug):
    """Get it right on 3 days in a row. The last one was today."""
    for day in range(3):
        a_day_passes(db)
        try_move(page, bug, "d8h4")


def test_gives_me_the_bug_that_cost_the_most(page, db):
    add_bug(db, 1, chance_lost=12)
    big = add_bug(db, 2, chance_lost=49)

    bug = next_bug(page)
    assert bug["id"] == big
    assert (bug["their_move"], bug["my_move"]) == ("g2g4", "d7d6")


def test_never_sends_the_answer_before_i_find_it(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    assert "d8h4" not in page.get("/bugs/next").text
    assert "d8h4" not in try_move(page, bug, "a7a6").text


def test_tells_the_best_move_from_a_good_one(page, db):
    bug = add_bug(db, 1, chance_lost=49)

    good = try_move(page, bug, "d7d5").json()
    assert (good["good"], good["best"]) == (True, False)
    assert good["good_moves"] == ["d8h4", "d7d5"]

    best = try_move(page, bug, "d8h4").json()
    assert (best["good"], best["best"]) == (True, True)


def test_says_why_only_after_i_find_a_good_move(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    assert try_move(page, bug, "d8h4").json()["why"] is None  # The checker isn't there yet.

    lines = {"d7d6": ["e1f2"], "d8h4": [], "d7d5": ["e1f2", "d8h4"]}
    checker.save_lines(db, bug, lines)
    assert try_move(page, bug, "a7a6").json()["why"] is None
    assert try_move(page, bug, "d8h4").json()["why"] == {
        "d7d6": {
            "reason": "You had checkmate in 1 move, and this let it go.",
            "arrows": [],
        },
        "d8h4": {
            "reason": "Checkmate. Your queen covers f2. Their own pieces block d1, f1, d2 and e2.",
            "arrows": ["h4f2"],
        },
        "d7d5": {"reason": "Threatens checkmate.", "arrows": []},
    }


def test_a_wrong_first_try_means_today_does_not_count(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    try_move(page, bug, "a7a6")
    assert try_move(page, bug, "d8h4").json()["times_solved"] == 0


def test_sending_the_same_try_twice_counts_once(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    try_move(page, bug, "d8h4")
    assert try_move(page, bug, "d8h4").json()["times_solved"] == 1


def test_a_bug_comes_back_tomorrow_until_it_is_fixed(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    for _ in range(3):
        assert next_bug(page)["id"] == bug
        try_move(page, bug, "d8h4")
        assert next_bug(page) is None
        a_day_passes(db)
    assert next_bug(page) is None


def test_a_bug_counts_as_fixed_after_3_good_days(page, db):
    fixed, almost = add_bug(db, 1, chance_lost=49), add_bug(db, 2, chance_lost=12)
    for day in range(3):
        assert page.get("/bugs/fixed").json() == {"count": 0}
        try_move(page, fixed, "d8h4")
        try_move(page, almost, "d8h4" if day < 2 else "a7a6")
        a_day_passes(db)
    assert page.get("/bugs/fixed").json() == {"count": 1}


def test_a_fixed_bug_comes_back_for_a_check_after_a_week(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    fix(page, db, bug)
    a_day_passes(db, days=6)
    assert next_bug(page) is None

    a_day_passes(db)
    check = next_bug(page)
    assert (check["id"], check["is_check"], check["times_solved"]) == (bug, True, 3)

    # Being a month late costs nothing.
    a_day_passes(db, days=30)
    assert next_bug(page)["is_check"]
    assert page.get("/bugs/fixed").json() == {"count": 1}


def test_passing_the_check_fixes_it_for_good(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    fix(page, db, bug)
    a_day_passes(db, days=7)
    assert try_move(page, bug, "d8h4").json()["times_solved"] == 3

    a_day_passes(db, days=100)
    assert next_bug(page) is None
    assert page.get("/bugs/fixed").json() == {"count": 1}


def test_a_wrong_first_try_on_the_check_opens_the_bug_again(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    fix(page, db, bug)
    a_day_passes(db, days=7)
    assert try_move(page, bug, "a7a6").json()["times_solved"] == 0
    assert page.get("/bugs/fixed").json() == {"count": 0}

    # Getting it right after that is not a first try, so I start over tomorrow.
    assert try_move(page, bug, "d8h4").json()["times_solved"] == 0
    a_day_passes(db)
    again = next_bug(page)
    assert (again["is_check"], again["times_solved"]) == (False, 0)

    fix(page, db, bug)
    assert page.get("/bugs/fixed").json() == {"count": 1}


def test_a_move_that_is_not_possible_is_not_a_try(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    assert try_move(page, bug, "a1a8").status_code == 404
    assert try_move(page, bug, "banana").status_code == 404
    assert try_move(page, 999, "d8h4").status_code == 404
    assert db.execute("SELECT count(*) FROM solves").fetchone() == (0,)


def test_says_how_many_games_are_still_being_checked(page, db):
    add_bug(db, 1, chance_lost=49)
    assert page.get("/bugs/next").json()["games_processing"] == 0
    db.execute("UPDATE games SET status = 'waiting'")
    assert page.get("/bugs/next").json()["games_processing"] == 1


def test_three_strikes_and_i_can_see_the_answer(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    for move in ("a7a6", "b7b6"):
        assert not try_move(page, bug, move).json()["can_show_me"]
    assert page.post(f"/bugs/{bug}/show-me").status_code == 409

    assert try_move(page, bug, "c7c6").json()["can_show_me"]
    assert page.post(f"/bugs/{bug}/show-me").json()["good_moves"] == ["d8h4", "d7d5"]


def test_after_looking_the_bug_comes_back_tomorrow(page, db):
    bug = add_bug(db, 1, chance_lost=49)
    for move in ("a7a6", "b7b6", "c7c6"):
        try_move(page, bug, move)
    page.post(f"/bugs/{bug}/show-me")
    assert next_bug(page) is None

    a_day_passes(db)
    db.execute("UPDATE shown SET shown_at = shown_at - interval '1 day'")
    back = next_bug(page)
    assert (back["id"], back["times_solved"], back["can_show_me"]) == (bug, 0, False)


def test_opens_one_certain_bug(page, db):
    small = add_bug(db, 1, chance_lost=12)
    add_bug(db, 2, chance_lost=49)
    answer = page.get(f"/bugs/{small}")
    assert answer.json()["bug"]["id"] == small
    assert "d8h4" not in answer.text
    assert page.get("/bugs/999999").status_code == 404


def test_the_warm_up_only_gets_bugs_that_cant_open_again(page, db):
    def warm_up():
        bug = page.get("/bugs/warm-up").json()["bug"]
        return bug and bug["id"]

    bug = add_bug(db, 1, chance_lost=50)
    try_move(page, bug, "d8h4")
    assert warm_up() is None  # Not fixed yet.

    fix(page, db, bug)
    assert warm_up() == bug
    try_move(page, bug, "a7a6")
    assert page.get("/bugs/fixed").json()["count"] == 1  # A wrong try changes nothing.

    # Now it's due for its check, and a wrong try would open it again.
    a_day_passes(db, 7)
    assert warm_up() is None


def test_the_warm_up_picks_the_one_i_saw_longest_ago(page, db):
    first, second = add_bug(db, 1, chance_lost=50), add_bug(db, 2, chance_lost=40)
    fix(page, db, first)
    fix(page, db, second)
    assert page.get("/bugs/warm-up").json()["bug"]["id"] == first
    try_move(page, first, "d8h4")
    assert page.get("/bugs/warm-up").json()["bug"]["id"] == second
