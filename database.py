"""How every part of Chess Coach reaches Postgres."""

import os

import psycopg


def connect():
    """Open a connection. The password comes from the server, never from the code."""
    return psycopg.connect(
        host=os.environ.get("POSTGRES_HOST", "localhost"),
        user="chess",
        dbname="chess",
        password=os.environ.get("POSTGRES_PASSWORD"),
        connect_timeout=3,
    )


def is_up():
    """Ask Postgres the smallest question there is and see if it answers."""
    try:
        with connect() as db:
            db.execute("SELECT 1")
        return True
    except psycopg.OperationalError:
        return False
