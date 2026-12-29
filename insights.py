"""Where in my games I make mistakes, and where my time goes."""

from player import PLAYER
from review import all_turns, find_mistakes

# The first move of each part of a game.
PARTS = {"start": 1, "middle": 11, "end": 26}

# How many games I want to see before I believe a number.
# Every game tells me about my clock, but a good game has no mistakes in it at all.
GAMES_FOR_CLOCK = 10
GAMES_FOR_MISTAKES = 50

# Every checked game, from my side. Games where a move can take days are left out,
# because their clock would hide everything else.
MY_GAMES = """
    SELECT url, raw,
           CASE WHEN lower(white) = %(me)s THEN 'white' ELSE 'black' END AS me,
           CASE WHEN lower(white) = %(me)s THEN 'black' ELSE 'white' END AS them,
           -- "900+10" means 900 seconds to start with, and 10 more for every move.
           split_part(time_control, '+', 1)::real AS first_seconds,
           coalesce(nullif(split_part(time_control, '+', 2), ''), '0')::real AS extra_seconds
    FROM games
    WHERE status = 'done' AND position('/' IN time_control) = 0
"""


def about_my_games(db):
    games, lost, lost_on_time = count_games(db)
    return {
        "games": games,
        "lost": lost,
        "lost_on_time": lost_on_time,
        "games_for_clock": GAMES_FOR_CLOCK,
        "games_for_mistakes": GAMES_FOR_MISTAKES,
        "parts": look_at_each_part(db),
    }


def count_games(db):
    """Count my games, the ones I lost, and the ones I lost because my time ran out."""
    return db.execute(
        f"""
        WITH my_games AS ({MY_GAMES})
        SELECT count(*),
               count(*) FILTER (WHERE raw -> them ->> 'result' = 'win'),
               count(*) FILTER (WHERE raw -> me ->> 'result' = 'timeout')
        FROM my_games
        """,
        {"me": PLAYER},
    ).fetchone()


def look_at_each_part(db):
    """For each part: how many games got there, my mistakes in it, and my time on it per game."""
    # Every mistake counts here, not only the ones that became a bug.
    mistakes = [
        (url, turn.ply) for url, turns in all_turns(db).items() for turn in find_mistakes(turns)
    ]
    rows = db.execute(
        f"""
        WITH my_games AS ({MY_GAMES}),
        my_moves AS (
            SELECT game_url, ply,
                   (ply + 1) / 2 AS move_number,
                   -- What I had before this move, plus the extra, minus what is left after it.
                   lag(seconds_left, 1, first_seconds) OVER (PARTITION BY game_url ORDER BY ply)
                       + extra_seconds - seconds_left AS seconds
            FROM moves JOIN my_games ON url = game_url
            -- White plays the odd turns and black the even ones.
            WHERE ply %% 2 = CASE me WHEN 'white' THEN 1 ELSE 0 END
        )
        SELECT width_bucket(move_number, %(first_moves)s) AS part,
               count(DISTINCT game_url),
               count(mistakes.ply),
               sum(seconds) / count(DISTINCT game_url)
        FROM my_moves
        LEFT JOIN unnest(%(urls)s::text[], %(plies)s::integer[]) AS mistakes (game_url, ply)
            USING (game_url, ply)
        GROUP BY part
        """,
        {
            "me": PLAYER,
            "first_moves": list(PARTS.values()),
            "urls": [url for url, _ in mistakes],
            "plies": [ply for _, ply in mistakes],
        },
    )
    found = {part: numbers for part, *numbers in rows}

    parts = []
    for number, (name, first_move) in enumerate(PARTS.items(), start=1):
        # No games got to this part yet, so there is nothing to count.
        games, bad_moves, seconds = found.get(number, (0, 0, 0))
        parts.append(
            {
                "name": name,
                "first_move": first_move,
                "games": games,
                "mistakes": bad_moves,
                "seconds": round(seconds or 0),
            }
        )
    return parts
