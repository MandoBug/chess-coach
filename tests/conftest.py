"""Shared by the tests that need a real Postgres."""

import os

import pytest

import database

os.environ.setdefault("POSTGRES_PASSWORD", "only-for-tests")


@pytest.fixture
def db():
    """A database with empty tables that disappear after each test."""
    # My Mac has no Postgres, so skip there. GitHub always has one, so never skip there.
    if "CI" not in os.environ and not database.is_up():
        pytest.skip("needs a Postgres")

    with database.connect() as connection:
        connection.execute("SET search_path TO pg_temp")
        database.create_tables(connection)
        yield connection
        connection.rollback()
