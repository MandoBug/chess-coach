"""How my rating and my results change over time."""

from player import PLAYER

# How a game ended, from Chess.com's words to mine. "They" becomes "you" when it was me.
HOW = {
    "checkmated": "checkmate",
    "timeout": "their time ran out",
    "resigned": "they gave up",
    "abandoned": "they left",
    "stalemate": "stalemate",
    "agreed": "agreed to a draw",
    "repetition": "same moves 3 times",
    "insufficient": "too few pieces left",
    "50move": "50 quiet moves",
    "timevsinsufficient": "time ran out",
}


def my_stats(db):
    """Return every rated game in the kind I play most, oldest first.

    Fast and slow games each have their own rating, so mixing them would make a jumpy line.
    """
    games = db.execute(
        """
        WITH my_games AS (
            SELECT end_time, raw,
                   raw ->> 'time_class' AS kind,
                   CASE WHEN lower(white) = %(me)s THEN 'white' ELSE 'black' END AS me,
                   CASE WHEN lower(white) = %(me)s THEN 'black' ELSE 'white' END AS them
            FROM games
            WHERE raw ->> 'rated' = 'true'
        )
        SELECT kind, end_time, me,
               (raw -> me ->> 'rating')::integer,
               raw -> me ->> 'result',
               raw -> them ->> 'result'
        FROM my_games
        WHERE kind = (SELECT mode() WITHIN GROUP (ORDER BY kind) FROM my_games)
        ORDER BY end_time
        """,
        {"me": PLAYER},
    ).fetchall()
    return {
        "kind": games[0][0] if games else None,
        "games": [
            {
                "played_on": played_on,
                "color": color,
                "rating": rating,
                **who_won(my_result, their_result),
            }
            for _, played_on, color, rating, my_result, their_result in games
        ],
    }


def how_it_ended(raw, white):
    """The same as below, but from everything Chess.com sent about one game."""
    me, them = ("white", "black") if white.lower() == PLAYER else ("black", "white")
    return {"color": me, **who_won(raw[me]["result"], raw[them]["result"])}


def who_won(my_result, their_result):
    """Chess.com says "win" for the winner, and how it ended for the other player."""
    if my_result == "win":
        return {"result": "won", "how": HOW.get(their_result, their_result)}
    how = HOW.get(my_result, my_result).replace("their", "your").replace("they", "you")
    return {"result": "lost" if their_result == "win" else "drew", "how": how}
