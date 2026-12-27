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
)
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
