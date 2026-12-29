"""Counting my mistakes and my time in each part of a game."""

import pytest
from psycopg.types.json import Jsonb

import insights


def add_game(db, number, clock, me="white", result="win", time_control="600", status="done"):
    """Add a game where my clock showed these seconds after each of my moves."""
    url = f"https://www.chess.com/game/live/{number}"
    them = "black" if me == "white" else "white"
    names = {me: "MandoBug", them: "someone"}
    results = {me: {"result": result}, them: {"result": "resigned" if result == "win" else "win"}}
    db.execute(
        """
        INSERT INTO games (url, white, black, end_time, time_control, raw, status)
        VALUES (%s, %s, %s, now(), %s, %s, %s)
        """,
        [url, names["white"], names["black"], time_control, Jsonb(results), status],
    )
    for move_number, seconds_left in enumerate(clock, start=1):
        whites_turn, blacks_turn = move_number * 2 - 1, move_number * 2
        my_turn, their_turn = (
            (whites_turn, blacks_turn) if me == "white" else (blacks_turn, whites_turn)
        )
        add_move(db, url, my_turn, seconds_left)
        # Their clock is way off on purpose, so it would show if it ever got mixed into mine.
        add_move(db, url, their_turn, 9999)
    return url


def add_move(db, url, ply, seconds_left):
    db.execute(
        "INSERT INTO moves (game_url, ply, move, score, seconds_left) VALUES (%s, %s, 'e4', 0, %s)",
        [url, ply, seconds_left],
    )


def add_mistake(db, url, ply):
    """After this move I'm down a queen, and after the next one all is fine again."""
    db.execute("UPDATE moves SET score = -900 WHERE game_url = %s AND ply = %s", [url, ply])


def parts(db):
    """Return only the numbers: games that got there, mistakes, and seconds a game."""
    found = insights.about_my_games(db)["parts"]
    return {part["name"]: (part["games"], part["mistakes"], part["seconds"]) for part in found}


def test_no_games_yet(db):
    result = insights.about_my_games(db)
    assert (result["games"], result["lost"], result["lost_on_time"]) == (0, 0, 0)
    assert parts(db) == {"start": (0, 0, 0), "middle": (0, 0, 0), "end": (0, 0, 0)}


def test_a_short_game_has_no_end(db):
    # 10 seconds a move for 12 moves.
    add_game(db, 1, clock=range(590, 470, -10))
    assert parts(db) == {"start": (1, 0, 100), "middle": (1, 0, 20), "end": (0, 0, 0)}


@pytest.mark.parametrize("me", ["white", "black"])
def test_my_time_and_not_theirs(db, me):
    # 1 second a move until move 25, then 20 seconds on move 26.
    add_game(db, 1, clock=[*range(599, 574, -1), 555], me=me)
    assert parts(db) == {"start": (1, 0, 10), "middle": (1, 0, 15), "end": (1, 0, 20)}


def test_time_is_the_average_of_the_games_that_got_there(db):
    add_game(db, 1, clock=[500] * 11)
    add_game(db, 2, clock=[400])
    assert parts(db)["start"] == (2, 0, 150)
    assert parts(db)["middle"] == (1, 0, 0)


def test_extra_time_for_every_move(db):
    # Two moves of 15 seconds, and I get 10 back each time.
    add_game(db, 1, clock=[895, 890], time_control="900+10")
    assert parts(db)["start"] == (1, 0, 30)


def test_mistakes_go_to_the_part_they_happened_in(db):
    game = add_game(db, 1, clock=[500] * 30)
    for move_number in (10, 11, 25, 26):
        add_mistake(db, game, ply=move_number * 2 - 1)
    assert [mistakes for _, mistakes, _ in parts(db).values()] == [1, 2, 1]


def test_losses_and_losses_on_time(db):
    add_game(db, 1, clock=[0], result="timeout")
    add_game(db, 2, clock=[0], result="checkmated", me="black")
    add_game(db, 3, clock=[0], result="win")
    result = insights.about_my_games(db)
    assert (result["games"], result["lost"], result["lost_on_time"]) == (3, 2, 1)


def test_leaves_out_slow_games_and_games_still_being_checked(db):
    add_game(db, 1, clock=[500], time_control="1/259200")
    add_game(db, 2, clock=[500], status="waiting")
    assert insights.about_my_games(db)["games"] == 0
    assert parts(db)["start"] == (0, 0, 0)
