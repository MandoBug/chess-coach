"""Comparing my games after a warm-up with the ones without it."""

import pytest
from fastapi.testclient import TestClient
from test_stats import add_game

import api
import warmups


@pytest.fixture
def page(db):
    api.app.dependency_overrides[api.open_database] = lambda: db
    yield TestClient(api.app)
    api.app.dependency_overrides.clear()


def warm_up(db, hours):
    """Finish one this many hours from now. The games in these tests use hours too."""
    db.execute("INSERT INTO warm_ups (finished_at) VALUES (now() + %s * interval '1 hour')", [hours])


def test_finishing_one_saves_it(page):
    assert page.post("/warm-ups").json()["warm_ups"] == 1
    assert page.post("/warm-ups").json() == {
        "warm_ups": 2,
        "with_one": {"games": 0, "won": 0},
        "without_one": {"games": 0, "won": 0},
    }


def test_sorts_my_games_into_with_and_without(db):
    warm_up(db, 1.5)
    add_game(db, 1, rating=100)  # Before my first warm-up, so it doesn't count at all.
    add_game(db, 2, rating=100)  # Half an hour after it.
    add_game(db, 3, rating=100, mine="resigned", theirs="win")
    add_game(db, 4, rating=100)
    warm_up(db, 4.9)
    add_game(db, 5, rating=100, mine="timeout", theirs="win")

    assert warmups.compare(db) == {
        "warm_ups": 2,
        "with_one": {"games": 2, "won": 1},
        "without_one": {"games": 2, "won": 1},
    }


def test_two_warm_ups_count_a_game_once(db):
    warm_up(db, 1.5)
    warm_up(db, 1.8)
    add_game(db, 2, rating=100)
    assert warmups.compare(db)["with_one"] == {"games": 1, "won": 1}


def test_nothing_to_compare_before_the_first_one(db):
    add_game(db, 1, rating=100)
    assert warmups.compare(db)["without_one"]["games"] == 0
