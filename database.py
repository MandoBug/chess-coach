"""How every part of Chess Coach reaches Postgres, and the tables they share."""

import os

import psycopg

TABLES = """
CREATE TABLE IF NOT EXISTS games (
    url             text PRIMARY KEY,
    white           text NOT NULL,
    black           text NOT NULL,
    end_time        timestamptz NOT NULL,
    time_control    text NOT NULL,
    pgn             text,
    -- Exactly what Chess.com sent, so new code can run on old games.
    raw             jsonb NOT NULL,

    -- For the checker: waiting, checking, done or failed.
    status          text NOT NULL DEFAULT 'waiting',
    checking_since  timestamptz,
    tries           integer NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS moves (
    game_url        text NOT NULL REFERENCES games,
    -- Counts every turn by itself, so ply 5 is white's move 3.
    ply             integer NOT NULL,
    move            text NOT NULL,
    -- What Stockfish says after this move, seen from white's side.
    -- Either a score, where 100 is one pawn ahead, or checkmate in this many moves.
    score           integer,
    mate            integer,
    seconds_left    real,
    PRIMARY KEY (game_url, ply)
);

-- What Stockfish expects after this move, both sides playing their best. Added on December 29.
ALTER TABLE moves ADD COLUMN IF NOT EXISTS next_moves text[];

CREATE TABLE IF NOT EXISTS bugs (
    id              integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    game_url        text NOT NULL,
    ply             integer NOT NULL,
    kind            text NOT NULL,
    -- The board before my move, and the moves that would have been good, best first.
    position        text NOT NULL,
    good_moves      text[] NOT NULL,
    chance_lost     real NOT NULL,
    UNIQUE (game_url, ply),
    FOREIGN KEY (game_url, ply) REFERENCES moves
);

-- For my old move and every good one: what Stockfish expects next, both sides playing their best.
CREATE TABLE IF NOT EXISTS lines (
    bug_id          integer NOT NULL REFERENCES bugs,
    move            text NOT NULL,
    next_moves      text[] NOT NULL,
    PRIMARY KEY (bug_id, move)
);

-- Every try at fixing a bug, right or wrong.
CREATE TABLE IF NOT EXISTS solves (
    id              integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    bug_id          integer NOT NULL REFERENCES bugs,
    tried_at        timestamptz NOT NULL DEFAULT now(),
    move            text NOT NULL,
    good            boolean NOT NULL
);

-- Every time I gave up on a bug and looked at the answer.
CREATE TABLE IF NOT EXISTS shown (
    bug_id          integer NOT NULL REFERENCES bugs,
    shown_at        timestamptz NOT NULL DEFAULT now()
);

-- Puzzles from Lichess. They are not in the backup, because Lichess can send them again.
CREATE TABLE IF NOT EXISTS puzzles (
    id              text PRIMARY KEY,    -- the name Lichess gave it
    position        text NOT NULL,       -- right before their move that starts the puzzle
    moves           text[] NOT NULL,     -- their move first, then mine, then theirs
    rating          integer NOT NULL,
    themes          text[] NOT NULL      -- like fork, or mateIn2
);

-- Every time I finished a puzzle or got a move wrong. This one is in the backup.
CREATE TABLE IF NOT EXISTS puzzle_tries (
    id              integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    puzzle_id       text NOT NULL,
    rating          integer NOT NULL,    -- how hard it was, in case the puzzle is gone later
    good            boolean NOT NULL,
    tried_at        timestamptz NOT NULL DEFAULT now()
);

-- The lesson it was part of, or 'warm-up', or nothing for a normal puzzle. Added on December 29.
ALTER TABLE puzzle_tries ADD COLUMN IF NOT EXISTS lesson text;

-- Every piece I tapped in "Spot the danger", right or wrong.
CREATE TABLE IF NOT EXISTS danger_taps (
    id              integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    position        text NOT NULL,
    square          text NOT NULL,
    good            boolean NOT NULL,
    tapped_at       timestamptz NOT NULL DEFAULT now()
);

-- Every warm-up I finished.
CREATE TABLE IF NOT EXISTS warm_ups (
    id              integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    finished_at     timestamptz NOT NULL DEFAULT now()
);

-- What I picked in the app. One row for each thing I can pick.
CREATE TABLE IF NOT EXISTS settings (
    name            text PRIMARY KEY,
    value           text NOT NULL
);
"""


def connect():
    """Open a connection. The password comes from the server, never from the code."""
    return psycopg.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        user="chess",
        dbname="chess",
        password=os.environ.get("POSTGRES_PASSWORD"),
        connect_timeout=3,
    )


def create_tables(db):
    """Make the tables the first time. After that, this does nothing."""
    db.execute(TABLES)


def is_up():
    """Ask Postgres the smallest question there is and see if it answers."""
    try:
        with connect() as db:
            db.execute("SELECT 1")
        return True
    except psycopg.OperationalError:
        return False
