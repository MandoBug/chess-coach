"""The API should answer even when Postgres is down, and never say "saved" too early."""

import asyncio
from contextlib import contextmanager

import pytest
from fastapi.testclient import TestClient

import database
import settings
from api import app

page = TestClient(app)


@pytest.mark.parametrize("postgres_answers, expected", [(True, "up"), (False, "down")])
def test_health_says_if_the_database_is_up(monkeypatch, postgres_answers, expected):
    monkeypatch.setattr(database, "is_up", lambda: postgres_answers)

    answer = page.get("/health")

    assert answer.status_code == 200
    assert answer.json() == {"api": "up", "database": expected}


def test_saves_before_it_answers(monkeypatch):
    happened = []

    @contextmanager
    def connect():
        yield "a database"
        happened.append("saved")

    monkeypatch.setattr(database, "connect", connect)
    monkeypatch.setattr(settings, "look", lambda db: "block-world")

    asyncio.run(ask("/look", lambda: happened.append("answered")))
    assert happened == ["saved", "answered"]


async def ask(path, on_answer):
    """Send one request without a browser, to see exactly when the answer goes out."""

    async def receive():
        return {"type": "http.request", "body": b""}

    async def send(message):
        if message["type"] == "http.response.start":
            on_answer()

    request = {
        "type": "http",
        "http_version": "1.1",
        "method": "GET",
        "path": path,
        "query_string": b"",
        "headers": [],
    }
    await app(request, receive, send)
