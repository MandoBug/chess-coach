"""My rating and results, in the order I played them."""

from psycopg.types.json import Jsonb

import stats


def add_game(db, number, rating, mine="win", theirs="resigned", me="white", **more):
    them = "black" if me == "white" else "white"
    names = {me: "MandoBug", them: "someone"}
    raw = {
        "time_class": "rapid",
        "rated": True,
        me: {"rating": rating, "result": mine},
        them: {"rating": 1500, "result": theirs},
        **more,
    }
    db.execute(
        """
        INSERT INTO games (url, white, black, end_time, time_control, raw)
        VALUES (%s, %s, %s, now() + %s * interval '1 hour', '600', %s)
        """,
        [
            f"https://www.chess.com/game/live/{number}",
            names["white"],
            names["black"],
            number,
            Jsonb(raw),
        ],
    )


def test_no_games_yet(db):
    assert stats.my_stats(db) == {"kind": None, "games": []}


def test_my_rating_in_the_order_i_played(db):
    add_game(db, 2, rating=269)
    add_game(db, 1, rating=140, me="black")
    games = stats.my_stats(db)["games"]
    assert [(game["rating"], game["color"]) for game in games] == [
        (140, "black"),
        (269, "white"),
    ]


def test_who_won_and_how(db):
    add_game(db, 1, 100, mine="win", theirs="checkmated")
    add_game(db, 2, 100, mine="timeout", theirs="win", me="black")
    add_game(db, 3, 100, mine="stalemate", theirs="stalemate")
    add_game(db, 4, 100, mine="something new", theirs="win")
    games = stats.my_stats(db)["games"]
    assert [(game["result"], game["how"]) for game in games] == [
        ("won", "checkmate"),
        ("lost", "your time ran out"),
        ("drew", "stalemate"),
        ("lost", "something new"),
    ]


def test_says_who_gave_up(db):
    add_game(db, 1, 100, mine="win", theirs="resigned")
    add_game(db, 2, 100, mine="resigned", theirs="win")
    assert [game["how"] for game in stats.my_stats(db)["games"]] == ["they gave up", "you gave up"]


def test_only_the_kind_i_play_most_and_only_rated(db):
    add_game(db, 1, rating=300)
    add_game(db, 2, rating=310)
    add_game(db, 3, rating=900, time_class="bullet")
    add_game(db, 4, rating=310, rated=False)
    result = stats.my_stats(db)
    assert result["kind"] == "rapid"
    assert [game["rating"] for game in result["games"]] == [300, 310]
