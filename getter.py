"""Get my new games from Chess.com and save them. Runs once an hour on the server."""

import os

import httpx2
from psycopg.types.json import Jsonb

import database

PLAYER = os.environ.get("PLAYER", "mandobug")
MONTHS = f"https://api.chess.com/pub/player/{PLAYER}/games/archives"

# Chess.com turns away programs that don't say who they are.
WHO_WE_ARE = f"chess-coach (player: {PLAYER}, contact: https://github.com/MandoBug/chess-coach)"


def main():
    with (
        httpx2.Client(headers={"User-Agent": WHO_WE_ARE}, timeout=30) as chess_com,
        database.connect() as db,
    ):
        database.create_tables(db)
        saved = get_new_games(chess_com, db)
    print(f"saved {saved} new games")


def get_new_games(chess_com, db):
    """Save every game we don't have yet and return how many there were."""
    saved = 0
    for month in months_to_check(chess_com, db):
        for game in ask(chess_com, month)["games"]:
            saved += save(db, game)
    return saved


def months_to_check(chess_com, db):
    """Return the months since my last saved game. The first time, that is all of them."""
    months = ask(chess_com, MONTHS)["archives"]
    last_saved = db.execute(
        "SELECT to_char(max(end_time) AT TIME ZONE 'UTC', 'YYYY/MM') FROM games"
    ).fetchone()[0]

    # Each address ends in its month, like 2026/12, so newer ones sort later.
    return [month for month in months if month[-7:] >= (last_saved or "")]


def ask(chess_com, address):
    """Return what Chess.com answered, or stop if the answer is not a yes."""
    answer = chess_com.get(address)
    answer.raise_for_status()
    return answer.json()


def save(db, game):
    """Save one game. Return 1 if it is new, or 0 if we already had it."""
    result = db.execute(
        """
        INSERT INTO games (url, white, black, end_time, time_control, pgn, raw)
        VALUES (%s, %s, %s, to_timestamp(%s), %s, %s, %s)
        ON CONFLICT DO NOTHING
        """,
        [
            game["url"],
            game["white"]["username"],
            game["black"]["username"],
            game["end_time"],
            game["time_control"],
            game.get("pgn"),
            Jsonb(game),
        ],
    )
    return result.rowcount


if __name__ == "__main__":
    main()
