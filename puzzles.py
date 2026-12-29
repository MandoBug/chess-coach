"""Get puzzles from Lichess and keep the good ones near my level.

Runs once a month. If every level is already full, it stops before downloading anything.
"""

import csv
from compression import zstd
from tempfile import TemporaryFile

import httpx2

import database
from player import WHO_WE_ARE

# Over 6 million puzzles in one file. They are free to use (CC0).
ALL_PUZZLES = "https://database.lichess.org/lichess_db_puzzle.csv.zst"

ONE_MB = 1024 * 1024

# Each level is 100 rating points. I start near the bottom, so this leaves room to grow.
LEVELS = range(400, 1600, 100)
PER_LEVEL = 2000

# Lichess players vote on puzzles, from -100 to 100. Only keep the ones many people liked.
WELL_LIKED = 90
MANY_PLAYS = 500


def main():
    with database.connect() as db:
        database.create_tables(db)
        room = room_left(db)
        if not any(room.values()):
            print("every level is full")
            return
        with TemporaryFile() as file:
            download(file)
            saved = fill(db, room, file)
    print(f"saved {saved} new puzzles")


def room_left(db):
    """Say how many more puzzles fit in each level."""
    room = dict.fromkeys(LEVELS, PER_LEVEL)
    rows = db.execute("SELECT rating / 100 * 100 AS level, count(*) FROM puzzles GROUP BY level")
    for level, count in rows:
        room[level] = PER_LEVEL - count
    return room


def download(file):
    """Save the file on disk first, a piece at a time, because it is too big for memory."""
    with httpx2.stream(
        "GET", ALL_PUZZLES, headers={"User-Agent": WHO_WE_ARE}, timeout=60
    ) as answer:
        answer.raise_for_status()
        size = int(answer.headers.get("Content-Length", 0))
        for number, piece in enumerate(answer.iter_bytes(ONE_MB), start=1):
            file.write(piece)
            if number % 25 == 0:
                print(f"downloaded {number} of {size // ONE_MB} MB")
    file.seek(0)


def fill(db, room, file):
    """Go through every puzzle until the levels are full. Return how many were saved."""
    saved = 0
    with zstd.open(file, "rt", newline="") as text:
        for puzzle in csv.DictReader(text):
            level = int(puzzle["Rating"]) // 100 * 100
            if room.get(level, 0) > 0 and is_good(puzzle) and save(db, puzzle):
                room[level] -= 1
                saved += 1
                if not any(room.values()):
                    break
    return saved


def is_good(puzzle):
    return int(puzzle["Popularity"]) >= WELL_LIKED and int(puzzle["NbPlays"]) >= MANY_PLAYS


def save(db, puzzle):
    """Save one puzzle. Return 1 if it is new, or 0 if we already had it."""
    result = db.execute(
        """
        INSERT INTO puzzles (id, position, moves, rating, themes)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT DO NOTHING
        """,
        [
            puzzle["PuzzleId"],
            puzzle["FEN"],
            puzzle["Moves"].split(),
            int(puzzle["Rating"]),
            puzzle["Themes"].split(),
        ],
    )
    return result.rowcount


if __name__ == "__main__":
    main()
