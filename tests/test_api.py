"""The API should answer even when Postgres is down."""

import pytest
from fastapi.testclient import TestClient

import database
from api import app

page = TestClient(app)


@pytest.mark.parametrize("postgres_answers, expected", [(True, "up"), (False, "down")])
def test_health_says_if_the_database_is_up(monkeypatch, postgres_answers, expected):
    monkeypatch.setattr(database, "is_up", lambda: postgres_answers)

    answer = page.get("/health")

    assert answer.status_code == 200
    assert answer.json() == {"api": "up", "database": expected}
